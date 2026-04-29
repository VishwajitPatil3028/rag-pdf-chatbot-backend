from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    status,
    BackgroundTasks,
    Depends,
)
import os
import uuid
from pydantic import BaseModel

from dotenv import load_dotenv

load_dotenv()


from app.services.rag_service import RAGService
from app.services.firebase_service import upload_pdf as firebase_upload
from app.db.database import SessionLocal
from app.db.models import Upload
from app.core.deps import get_current_user
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("UploadRoute")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024


class UploadRequest(BaseModel):
    text: str


@router.post("/upload")
def upload_data(request: UploadRequest, user: str = Depends(get_current_user)):
    logger.info(f"[UPLOAD-TEXT] request | user={user}")
    RAGService.add_text(request.text, user)
    return {"message": "Data added successfully!"}


def process_pdf(file_path: str, upload_id: int, user_id: str):
    db = SessionLocal()
    try:
        logger.info(f"[BG] start processing | file={file_path} user={user_id}")

        filename = os.path.basename(file_path)

        # Upload to Firebase
        firebase_url = firebase_upload(file_path, filename)
        logger.info(f"[BG] Firebase upload done | url={firebase_url}")

        result = RAGService.add_pdf(file_path, user_id)

        upload = db.get(Upload, upload_id)


        if result["status"] == "failed":
            upload.status = "failed"

            if result["reason"] == "scanned_pdf":
                upload.error = (
                    "This appears to be a scanned PDF. No extractable text found."
                )
            else:
                upload.error = "No usable content found in the document."

            db.commit()
            logger.warning(f"[BG] failed | upload_id={upload_id} reason={upload.error}")
            return

        upload.status = "ready"
        upload.firebase_url = firebase_url
        upload.error = None

        db.commit()

        logger.info(f"[BG] done | upload_id={upload_id}")

        os.remove(file_path)

    except Exception as e:
        logger.error(f"[BG] failed | upload_id={upload_id} error={e}")

        upload = db.get(Upload, upload_id)
        if upload:
            upload.status = "failed"
            upload.error = "Processing failed due to internal error"
            db.commit()

    finally:
        db.close()


@router.post("/upload/pdf")
async def upload_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user: str = Depends(get_current_user),
):
    try:
        logger.info(f"[UPLOAD-PDF] request | user={user} file={file.filename}")

        if not file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files allowed")

        contents = await file.read()

        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="File too large")

        unique_filename = f"{uuid.uuid4()}.pdf"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        with open(file_path, "wb") as f:
            f.write(contents)

        logger.info(f"[UPLOAD-PDF] saved | path={file_path}")

        db = SessionLocal()
        upload = Upload(filename=unique_filename, status="processing")

        db.add(upload)
        db.commit()
        db.refresh(upload)
        db.close()

        logger.info(f"[UPLOAD-PDF] db record created | id={upload.id}")

        background_tasks.add_task(process_pdf, file_path, upload.id, user)

        logger.info(f"[UPLOAD-PDF] background task started | id={upload.id}")

        return {"message": "Processing started", "upload_id": upload.id}

    except Exception as e:
        logger.error(f"[UPLOAD-PDF] failed | error={e}")
        raise HTTPException(status_code=500, detail="Upload failed")


@router.get("/upload/status/{upload_id}")
def get_upload_status(upload_id: int):
    db = SessionLocal()
    upload = db.query(Upload).get(upload_id)

    if not upload:
        db.close()
        return {"error": "Not found"}

    result = {
        "filename": upload.filename,
        "status": upload.status,
        "firebase_url": upload.firebase_url,
        "error": upload.error,
    }
    db.close()

    logger.info(f"[UPLOAD-STATUS] id={upload_id} status={result['status']}")

    return result
