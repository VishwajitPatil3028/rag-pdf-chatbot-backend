from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma


def get_vector_store(user_id: str):
    embeddings = OpenAIEmbeddings()

    db = Chroma(
        collection_name=f"user_{user_id}",
        embedding_function=embeddings,
        persist_directory="db",
    )

    return db