from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.db.database import SessionLocal
from app.db.models import User
from app.auth.auth import hash_password, verify_password, create_access_token
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("AuthRoute")


class AuthRequest(BaseModel):
    username: str
    password: str


@router.post("/signup")
def signup(request: AuthRequest):
    logger.info(f"[SIGNUP] user={request.username}")

    db = SessionLocal()

    existing = db.query(User).filter(User.username == request.username).first()
    if existing:
        logger.warning("[SIGNUP] already exists")
        raise HTTPException(400, "User exists")

    user = User(
        username=request.username,
        password=hash_password(request.password),
    )

    db.add(user)
    db.commit()
    db.close()

    logger.info("[SIGNUP] success")

    return {"message": "User created"}


@router.post("/login")
def login(request: AuthRequest):
    logger.info(f"[LOGIN] user={request.username}")

    db = SessionLocal()
    user = db.query(User).filter(User.username == request.username).first()

    if not user or not verify_password(request.password, user.password):
        logger.warning("[LOGIN] invalid credentials")
        raise HTTPException(401, "Invalid credentials")

    token = create_access_token({"sub": user.username})
    db.close()

    logger.info("[LOGIN] success")

    return {"access_token": token}
