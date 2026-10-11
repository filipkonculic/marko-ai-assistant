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
