from app.db.database import SessionLocal
from app.db.models import ChatMessage


class MemoryService:

    @staticmethod
    def get_history(session_id: str):
        db = SessionLocal()
        try:
            messages = (
                db.query(ChatMessage)
                .filter(ChatMessage.session_id == session_id)
                .order_by(ChatMessage.id.asc())
                .all()
            )

            return [
                {"role": m.role, "content": m.content}
                for m in messages
            ]

        finally:
            db.close()

    @staticmethod
    def add_message(session_id: str, role: str, content: str):
        db = SessionLocal()
        try:
            msg = ChatMessage(
                session_id=session_id,
                role=role,
                content=content
            )

            db.add(msg)
            db.commit()

        finally:
            db.close()