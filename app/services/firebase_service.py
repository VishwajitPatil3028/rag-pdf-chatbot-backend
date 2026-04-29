import firebase_admin
from firebase_admin import credentials, storage
import os
import json


if not firebase_admin._apps:
    try:
        firebase_json = os.getenv("FIREBASE_CREDENTIALS")

        if not firebase_json:
            raise ValueError("FIREBASE_CREDENTIALS not set")

        cred_dict = json.loads(firebase_json)

        cred = credentials.Certificate(cred_dict)

        firebase_admin.initialize_app(
            cred,
            {
                "storageBucket": os.getenv("FIREBASE_BUCKET"),
            },
        )

        print("✅ Firebase initialized")

    except Exception as e:
        print("❌ Firebase init failed:", e)


def upload_pdf(file_path, filename):
    try:
        bucket = storage.bucket()
        blob = bucket.blob(f"pdfs/{filename}")

        blob.upload_from_filename(file_path)
        blob.make_public()

        if blob.exists():
            print("✅ File uploaded successfully:", blob.public_url)
            return blob.public_url
        else:
            raise Exception("Upload failed")

    except Exception as e:
        print("❌ Firebase upload error:", e)
        raise e