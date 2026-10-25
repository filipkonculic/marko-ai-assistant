from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

import numpy as np


@dataclass(frozen=True)
class VectorSearchResult:
    chunk_id: UUID
    score: float


class VectorStore(ABC):
    """Storage-neutral vector store where higher scores mean better matches."""

    @staticmethod
    def _validate_replacement(
        chunk_ids: list[UUID],
        embeddings: np.ndarray,
    ) -> None:
        if embeddings.ndim != 2 or (len(embeddings) > 0 and embeddings.shape[1] == 0):
            raise ValueError("Embedding podaci moraju biti dvodimenzionalna matrica.")
        if len(chunk_ids) != len(embeddings):
            raise ValueError(
                "Broj identifikatora segmenata i embeddinga se ne podudara."
            )
        if len(chunk_ids) != len(set(chunk_ids)):
            raise ValueError("Identifikatori segmenata moraju biti jedinstveni.")
        if not np.all(np.isfinite(embeddings)):
            raise ValueError("Embedding podaci moraju sadržavati konačne brojeve.")

    @staticmethod
    def _validate_search(query_embedding: np.ndarray, top_k: int) -> None:
        if query_embedding.ndim != 1 or query_embedding.size == 0:
            raise ValueError("Upit mora biti jednodimenzionalni embedding.")
        if not np.all(np.isfinite(query_embedding)):
            raise ValueError("Embedding upita mora sadržavati konačne brojeve.")
        if top_k <= 0:
            raise ValueError("Broj rezultata mora biti pozitivan.")

    @abstractmethod
    def replace(self, chunk_ids: list[UUID], embeddings: np.ndarray) -> None:
        """Replace the indexed collection with chunk identifiers and vectors."""
        raise NotImplementedError

    @abstractmethod
    def delete(self) -> None:
        """Delete the stored collection if it exists."""
        raise NotImplementedError

    @abstractmethod
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int,
        min_score: float | None,
        allowed_chunk_ids: set[UUID],
    ) -> list[VectorSearchResult]:
        """Return best-first allowed chunk identifiers and similarity scores."""
        raise NotImplementedError
