from typing import Protocol

import numpy as np
from django.conf import settings
from django.db.models import Q
from sentence_transformers import SentenceTransformer

from knowledge.models import DocumentChunk, DocumentVersion, KnowledgeBaseIndex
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
        [f"passage: {chunk.text}" for chunk in chunks],
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    vector_store.replace([chunk.id for chunk in chunks], embeddings)


def rebuild_vector_index(
    replacement_version: DocumentVersion,
    vector_store: VectorStore,
    embedding_model: EmbeddingModel,
    knowledge_base_index: KnowledgeBaseIndex,
) -> None:
    chunks = list(
        DocumentChunk.objects.filter(
            knowledge_base_index=knowledge_base_index,
            document_version__document__is_active=True,
        ).filter(
            Q(document_version=replacement_version)
            | Q(document_version__is_active=True)
        )
        .exclude(
            ~Q(document_version=replacement_version),
            document_version__document_id=replacement_version.document_id,
        )
        .order_by("document_version_id", "position")
    )
    build_vector_index(chunks, vector_store, embedding_model)
