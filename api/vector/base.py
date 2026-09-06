from abc import ABC, abstractmethod

import numpy as np


class VectorStore(ABC):
    """Storage-neutral vector store where higher scores mean better matches."""

    @abstractmethod
    def replace(self, chunks: list[dict], embeddings: np.ndarray) -> None:
        """Replace the indexed collection with the supplied chunks and vectors."""
        raise NotImplementedError

    @abstractmethod
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int,
        min_score: float | None,
    ) -> list[dict]:
        """Return best-first chunks containing a comparable embedding_score."""
        raise NotImplementedError
