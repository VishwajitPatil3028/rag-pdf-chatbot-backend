from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyMuPDFLoader

# OLD (local vector DB - REMOVE IN PROD)
# from app.vectorstore.chroma_db import get_vector_store

# NEW (Pinecone vector DB)
from app.services.pinecone_service import get_vector_store

from app.core.logger import get_logger

logger = get_logger("RAGService")


class RAGService:

    @staticmethod
    def add_text(text: str, user_id: str):
        logger.info(f"[TEXT] Start | user={user_id}")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1200,
            chunk_overlap=150,
        )

        docs = splitter.create_documents([text])
        logger.info(f"[TEXT] Chunking done | chunks={len(docs)}")

        # OLD (Chroma)
        # db = get_vector_store(user_id)

        # NEW (Pinecone - multi-user isolation using namespace)
        db = get_vector_store(user_id)

        db.add_documents(docs)
        logger.info(f"[TEXT] Stored in Pinecone | user={user_id}")

    
    @staticmethod
    def add_pdf(file_path: str, user_id: str):
        logger.info(f"[PDF] Start | file={file_path} user={user_id}")

        loader = PyMuPDFLoader(file_path)
        documents = loader.load()

        logger.info(f"[PDF] Loaded | pages={len(documents)}")

        #  Detect scanned PDF (no text)
        if all(not doc.page_content.strip() for doc in documents):
            logger.warning("[PDF] Scanned PDF detected (no extractable text)")

            return {"status": "failed", "reason": "scanned_pdf"}

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1200,
            chunk_overlap=150,
        )

        docs = splitter.split_documents(documents)

        logger.info(f"[PDF] Chunking done | chunks={len(docs)}")

        if not docs:
            logger.warning("[PDF] No usable chunks found")

            return {"status": "failed", "reason": "no_content"}

        db = get_vector_store(user_id)
        db.add_documents(docs)

        logger.info(f"[PDF] Embeddings + Pinecone store done | user={user_id}")

        return {"status": "success", "chunks": len(docs)}

    @staticmethod
    def retrieve_context(question: str, user_id: str):
        logger.info(f"[RETRIEVE] question={question} user={user_id}")

        db = get_vector_store(user_id)

        docs = db.similarity_search(question, k=5)

        logger.info(f"[RETRIEVE] docs_found={len(docs)}")

        if not docs:
            return ""

        return "\n\n---\n\n".join([doc.page_content for doc in docs])
