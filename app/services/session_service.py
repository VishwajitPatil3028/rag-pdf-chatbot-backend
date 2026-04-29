from app.db.database import SessionLocal
from app.db.models import ChatSession
from app.core.logger import get_logger

logger = get_logger("SessionService")


class SessionService:

    @staticmethod
    def create_session(user_id: str, session_id: str):
        db = SessionLocal()
        try:
            session = ChatSession(
                user_id=user_id,
                session_id=session_id,
                title="New Chat"
            )
            db.add(session)
            db.commit()
        finally:
            db.close()

    @staticmethod
    def get_sessions(user_id: str):
        db = SessionLocal()
        try:
            sessions = (
                db.query(ChatSession)
                .filter(ChatSession.user_id == user_id)
                .order_by(ChatSession.created_at.desc())
                .all()
            )

            return [
                {
                    "session_id": s.session_id,
                    "title": s.title
                }
                for s in sessions
            ]
        finally:
            db.close()

            