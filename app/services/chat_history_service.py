from app.db.database import SessionLocal
from app.db.models import ChatMessage


class ChatHistoryService:

    @staticmethod
    def save_message(user_id: str, session_id: str, role: str, content: str):
        db = SessionLocal()
        try:
            msg = ChatMessage(
                user_id=user_id,
                session_id=session_id,
                role=role,
                content=content,
            )
            db.add(msg)
            db.commit()
        finally:
            db.close()

    @staticmethod
    def get_history(session_id: str, user_id: str):
        db = SessionLocal()
        try:
            messages = (
                db.query(ChatMessage)
                .filter(
                    ChatMessage.session_id == session_id,
                    ChatMessage.user_id == user_id,
                )
                .order_by(ChatMessage.id.asc())
                .all()
            )

            return [{"role": m.role, "content": m.content} for m in messages]
        finally:
            db.close()
