from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from vector.base import VectorStore
from vector.numpy import NumpyVectorStore


def create_vector_store(implementation: str) -> VectorStore:
    if implementation == "numpy":
        return NumpyVectorStore(
            settings.RAG_CHUNKS_PATH,
            settings.RAG_INDEX_PATH,
        )
    raise ImproperlyConfigured(
        f"Vector store {implementation!r} is not implemented."
    )
