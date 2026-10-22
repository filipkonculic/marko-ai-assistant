from uuid import UUID

import numpy as np
from django.db import transaction
from pgvector.django import CosineDistance

from knowledge.models import ChunkEmbedding, DocumentChunk, KnowledgeBaseIndex
from vector.base import VectorSearchResult, VectorStore


class PgVectorStore(VectorStore):
    def __init__(self, storage_identifier: str):
        self.storage_identifier = storage_identifier

    def replace(self, chunk_ids: list[UUID], embeddings: np.ndarray) -> None:
        if len(chunk_ids) != len(embeddings):
            raise ValueError(
                "Broj identifikatora segmenata i embeddinga se ne podudara."
            )

        index = self._get_index()
        self._validate_chunks(index, chunk_ids)
        self._validate_embeddings(embeddings)
        stored_embeddings = [
            ChunkEmbedding(chunk_id=chunk_id, vector=embedding)
            for chunk_id, embedding in zip(chunk_ids, embeddings, strict=True)
        ]
        with transaction.atomic():
            self._embeddings(index).delete()
            ChunkEmbedding.objects.bulk_create(stored_embeddings)

    def delete(self) -> None:
        try:
            index = self._get_index()
        except KnowledgeBaseIndex.DoesNotExist:
            return
        self._embeddings(index).delete()

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int,
        min_score: float | None,
        allowed_chunk_ids: set[UUID],
    ) -> list[VectorSearchResult]:
        if not allowed_chunk_ids:
            return []

        index = self._get_index()
        candidates = self._embeddings(index).filter(chunk_id__in=allowed_chunk_ids)
        candidates = candidates.annotate(
            distance=CosineDistance("vector", query_embedding)
        )
        if min_score is not None:
            candidates = candidates.filter(distance__lte=1.0 - min_score)
        candidates = candidates.order_by("distance")[:top_k]
        return [
            VectorSearchResult(
                chunk_id=candidate.chunk_id,
                score=1.0 - candidate.distance,
            )
            for candidate in candidates
        ]

    def _get_index(self) -> KnowledgeBaseIndex:
        return KnowledgeBaseIndex.objects.get(
            storage_identifier=self.storage_identifier
        )

    @staticmethod
    def _embeddings(index: KnowledgeBaseIndex):
        return ChunkEmbedding.objects.filter(chunk__knowledge_base_index=index)

    @staticmethod
    def _validate_chunks(
        index: KnowledgeBaseIndex,
        chunk_ids: list[UUID],
    ) -> None:
        if len(chunk_ids) != len(set(chunk_ids)):
            raise ValueError("Identifikatori segmenata moraju biti jedinstveni.")
        stored_chunk_ids = set(
            DocumentChunk.objects.filter(
                knowledge_base_index=index,
                id__in=chunk_ids,
            ).values_list("id", flat=True)
        )
        if stored_chunk_ids != set(chunk_ids):
            raise ValueError("Segmenti ne pripadaju odabranom indeksu baze znanja.")

    @staticmethod
    def _validate_embeddings(embeddings: np.ndarray) -> None:
        if embeddings.ndim != 2 or (len(embeddings) > 0 and embeddings.shape[1] == 0):
            raise ValueError("Embedding podaci moraju biti dvodimenzionalna matrica.")
