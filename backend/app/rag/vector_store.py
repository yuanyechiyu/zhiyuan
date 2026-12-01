from functools import lru_cache

from langchain_postgres import PGVector

from app.core.config import settings
from app.core.models import get_embedding_model

COLLECTION_NAME = "knowledge_base"
EMBEDDING_LENGTH = 1024

@lru_cache
def get_vector_store() -> PGVector:
    return PGVector(
        embeddings=get_embedding_model(),
        collection_name=COLLECTION_NAME,
        connection=settings.database_url,
        use_jsonb=True,
        embedding_length=EMBEDDING_LENGTH,
    )

def store_documents(docs) -> list[str]:
    return get_vector_store().add_documents(docs)

def search(query: str,k: int = 4,filter=None):
    return get_vector_store().similarity_search_with_score(query, k=k,filter=filter)

def delete_by_ids(ids: list[str]) -> None:
    if ids:
        get_vector_store().delete(ids=ids)

def delete_all():
    get_vector_store().delete()