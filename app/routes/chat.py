from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Generator

from app.core.deps import get_current_user
from app.services.pinecone_service import get_vector_store
from app.core.logger import get_logger

from app.db.database import SessionLocal
from app.db.models import ChatSession
from app.services.session_service import SessionService


from app.services.chat_history_service import ChatHistoryService
from langchain_openai import ChatOpenAI

router = APIRouter()
logger = get_logger("ChatRoute")


class ChatRequest(BaseModel):
    question: str


def build_rag_prompt(context: str, question: str) -> str:
    return f"""
You are a friendly document-based AI assistant.

Behavior Rules:

### 🟢 Greetings
If user greets (hi, hello, hey):
Respond warmly and say:
"I’m your document assistant. I can answer questions based on your uploaded PDFs."

---

### 🟡 Document Questions
- Answer ONLY from context
- Combine multiple parts if needed

---

### 🔴 Out of scope
If answer not found in context OR unrelated:
Say:
"I’m designed to answer questions based on the provided documents, and I couldn’t find relevant information for your question."

---

### ❌ Rules
- No hallucination
- No guessing
- No external knowledge

---

Context:
{context}

Question:
{question}

Answer:
"""


def build_stream_prompt(context: str, question: str) -> str:
    return f"""
You are a streaming document assistant.

Rules:
- Answer ONLY from context
- Keep it short
- No hallucination

If greeting:
Respond friendly + mention PDFs

If not in context:
Say:
"I couldn’t find relevant information in the uploaded documents."

---

Context:
{context}

Question:
{question}

Answer:
"""


def generate_title(text: str) -> str:
    return text[:40] + "..." if len(text) > 40 else text


@router.post("/chat")
def chat(
    request: ChatRequest,
    session_id: str,
    user_id: str = Depends(get_current_user),
):
    try:
        logger.info(f"[CHAT] user={user_id}")

        # SAVE USER MESSAGE
        ChatHistoryService.save_message(user_id, session_id, "user", request.question)

        # =========================
        # UPDATE SESSION TITLE (FIXED)
        # =========================
        db = SessionLocal()
        try:
            session = (
                db.query(ChatSession)
                .filter(
                    ChatSession.session_id == session_id,
                    ChatSession.user_id == user_id,
                )
                .first()
            )

            if not session:
                logger.warning(f"[CHAT] Session not found | session_id={session_id}")
            else:
                if not session.title or session.title.lower() == "new chat":
                    session.title = generate_title(request.question)
                    db.commit()
                    db.refresh(session)

                    logger.info(f"[CHAT] Title updated → {session.title}")

        finally:
            db.close()

        # =========================
        # RAG (unchanged here)
        # =========================
        vectorstore = get_vector_store(user_id)

        results = vectorstore.similarity_search_with_score(request.question, k=10)

        docs = [doc for doc, _ in results]

        logger.info(f"[RAG] docs_found={len(docs)}")

        if not docs:
            context = "No relevant context found."
        else:
            context = "\n\n".join([doc.page_content[:1000] for doc in docs])

        prompt = f"""
You are a helpful document-based AI assistant.

Rules:
- Answer using the provided context.
- If answer is partially available, answer as best as possible.
- Only say "I couldn't find relevant information" if nothing is useful.

Context:
{context}

Question:
{request.question}

Answer:
"""

        llm = ChatOpenAI(temperature=0)

        response = llm.invoke(
            [
                {"role": "system", "content": "You are a strict RAG assistant."},
                {"role": "user", "content": prompt},
            ]
        )

        # SAVE BOT MESSAGE
        ChatHistoryService.save_message(
            user_id, session_id, "assistant", response.content
        )

        return {"answer": response.content}

    except Exception as e:
        logger.error(f"[CHAT ERROR] {e}")
        return {"answer": "Something went wrong"}


@router.post("/chat/stream")
def chat_stream(
    request: ChatRequest,
    session_id: str,
    user_id: str = Depends(get_current_user),
):
    logger.info(f"[STREAM] user={user_id}")

    ChatHistoryService.save_message(user_id, session_id, "user", request.question)

    db = SessionLocal()
    try:
        session = (
            db.query(ChatSession)
            .filter(
                ChatSession.session_id == session_id,
                ChatSession.user_id == user_id,
            )
            .first()
        )

        if session and (not session.title or session.title.lower() == "new chat"):
            session.title = generate_title(request.question)
            db.commit()
            db.refresh(session)

            logger.info(f"[STREAM] Title updated → {session.title}")
        else:
            logger.info(f"[STREAM] Title unchanged")

    finally:
        db.close()

    vectorstore = get_vector_store(user_id)

    # optional: normalize query
    question = request.question.lower().replace("normalisation", "normalization")

    results = vectorstore.similarity_search_with_score(question, k=10)

    docs = [doc for doc, _ in results]

    logger.info(f"[STREAM RAG] docs_found={len(docs)}")

    # DEBUG (optional)
    for i, (doc, score) in enumerate(results):
        print(f"\n--- DOC {i} | SCORE: {score} ---")
        print(doc.page_content[:200])

    if not docs:
        context = "No relevant context found."
    else:
        context = "\n\n".join([doc.page_content[:1000] for doc in docs])

    prompt = f"""
You are a helpful document-based AI assistant.

Rules:
- Answer using the provided context.
- If answer is partially available, answer as best as possible.
- Only say "I couldn't find relevant information" if nothing is useful.
- Do NOT hallucinate.

Context:
{context}

Question:
{request.question}

Answer:
"""

    llm = ChatOpenAI(temperature=0)

    def generate():
        full_response = ""

        stream = llm.stream(
            [
                {"role": "system", "content": "You are a strict RAG assistant."},
                {"role": "user", "content": prompt},
            ]
        )

        for chunk in stream:
            content = chunk.content or ""
            full_response += content
            yield content

        ChatHistoryService.save_message(user_id, session_id, "assistant", full_response)

    return StreamingResponse(generate(), media_type="text/plain")


@router.post("/chat/session/create")
def create_session(session_id: str, user_id: str = Depends(get_current_user)):
    SessionService.create_session(user_id, session_id)
    return {"message": "Session created"}


@router.get("/chat/sessions")
def get_sessions(user_id: str = Depends(get_current_user)):
    sessions = SessionService.get_sessions(user_id)
    return {"sessions": sessions}


@router.get("/chat/history/{session_id}")
def get_chat_history(
    session_id: str,
    user_id: str = Depends(get_current_user),
):
    history = ChatHistoryService.get_history(session_id, user_id)
    return {"messages": history}
