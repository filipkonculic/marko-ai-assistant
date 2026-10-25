from typing import Protocol

import numpy as np
from django.conf import settings
from sentence_transformers import SentenceTransformer

from knowledge.models import DocumentChunk
from vector.base import VectorStore


class EmbeddingModel(Protocol):
    def encode(
        self,
        texts: list[str],
        *,
        normalize_embeddings: bool,
        show_progress_bar: bool,
    ) -> np.ndarray: ...


def create_embedding_model(model_name: str) -> EmbeddingModel:
    return SentenceTransformer(
        model_name,
        cache_folder=str(settings.MODEL_CACHE_ROOT),
    )


def build_vector_index(
    chunks: list[DocumentChunk],
    vector_store: VectorStore,
    embedding_model: EmbeddingModel,
) -> None:
    if not chunks:
        vector_store.replace([], np.empty((0, 0), dtype=np.float32))
        return
    embeddings = embedding_model.encode(
        [chunk.text for chunk in chunks],
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    vector_store.replace([chunk.id for chunk in chunks], embeddings)
