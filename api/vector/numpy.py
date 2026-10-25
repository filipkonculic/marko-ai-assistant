import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

import numpy as np

from vector.base import VectorSearchResult, VectorStore


class NumpyVectorStore(VectorStore):
    def __init__(self, index_path: Path):
        self.index_path = index_path
        self._chunk_ids: list[UUID] | None = None
        self._embeddings: np.ndarray | None = None
        self._index_modified_at: int | None = None

    def replace(self, chunk_ids: list[UUID], embeddings: np.ndarray) -> None:
        self._validate_replacement(chunk_ids, embeddings)

        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with NamedTemporaryFile(
                dir=self.index_path.parent,
                suffix=".npz",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
            np.savez_compressed(
                temporary_path,
                chunk_ids=np.asarray([str(chunk_id) for chunk_id in chunk_ids]),
                embeddings=embeddings,
            )
            os.replace(temporary_path, self.index_path)
        finally:
            if temporary_path is not None and temporary_path.exists():
                temporary_path.unlink()

        self._chunk_ids = list(chunk_ids)
        self._embeddings = embeddings
        self._index_modified_at = self.index_path.stat().st_mtime_ns

    def delete(self) -> None:
        self.index_path.unlink(missing_ok=True)
        self._chunk_ids = None
        self._embeddings = None
        self._index_modified_at = None

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int,
        min_score: float | None,
        allowed_chunk_ids: set[UUID],
    ) -> list[VectorSearchResult]:
        self._validate_search(query_embedding, top_k)
        self._load_if_needed()
        if not allowed_chunk_ids:
            return []

        allowed_mask = np.fromiter(
            (chunk_id in allowed_chunk_ids for chunk_id in self._chunk_ids),
            dtype=bool,
            count=len(self._chunk_ids),
        )
        if not np.any(allowed_mask):
            return []

        chunk_ids = [
            chunk_id
            for chunk_id, is_allowed in zip(
                self._chunk_ids,
                allowed_mask,
                strict=True,
            )
            if is_allowed
        ]
        scores = self._embeddings[allowed_mask] @ query_embedding
        top_indices = sorted(
            range(len(scores)),
            key=lambda index: (-float(scores[index]), str(chunk_ids[index])),
        )[:top_k]
        return [
            VectorSearchResult(
                chunk_id=chunk_ids[index],
                score=float(scores[index]),
            )
            for index in top_indices
            if min_score is None or scores[index] >= min_score
        ]

    def _load_if_needed(self) -> None:
        if not self.index_path.exists():
            raise RuntimeError("Vektorski indeks ne postoji. Prvo pokrenite ingestion.")
        index_modified_at = self.index_path.stat().st_mtime_ns
        if (
            self._chunk_ids is not None
            and self._embeddings is not None
            and self._index_modified_at == index_modified_at
        ):
            return
        with np.load(self.index_path) as data:
            if "chunk_ids" not in data:
                raise RuntimeError(
                    "Vektorski indeks koristi zastarjeli format. Ponovo ga izgradite pokretanjem ingestiona."
                )
            chunk_ids = [UUID(value) for value in data["chunk_ids"].tolist()]
            embeddings = data["embeddings"]
        if len(chunk_ids) != len(embeddings):
            raise RuntimeError(
                "Broj identifikatora segmenata i embeddinga se ne podudara."
            )
        self._chunk_ids = chunk_ids
        self._embeddings = embeddings
        self._index_modified_at = index_modified_at
