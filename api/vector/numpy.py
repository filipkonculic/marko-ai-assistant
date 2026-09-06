import json
from pathlib import Path

import numpy as np

from vector.base import VectorStore


class NumpyVectorStore(VectorStore):
    def __init__(self, chunks_path: Path, index_path: Path):
        self.chunks_path = chunks_path
        self.index_path = index_path
        self._chunks: list[dict] | None = None
        self._embeddings: np.ndarray | None = None

    def replace(self, chunks: list[dict], embeddings: np.ndarray) -> None:
        self.chunks_path.parent.mkdir(parents=True, exist_ok=True)
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        with self.chunks_path.open("w", encoding="utf-8") as file:
            for item in chunks:
                file.write(json.dumps(item, ensure_ascii=False) + "\n")
        np.savez_compressed(self.index_path, embeddings=embeddings)
        self._chunks = chunks
        self._embeddings = embeddings

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int,
        min_score: float | None,
    ) -> list[dict]:
        self._load_if_needed()
        scores = self._embeddings @ query_embedding
        top_indices = np.argsort(scores)[::-1][:top_k]
        candidates = []
        for index in top_indices:
            item = dict(self._chunks[index])
            item["embedding_score"] = float(scores[index])
            candidates.append(item)
        return [
            item
            for item in candidates
            if min_score is None or item["embedding_score"] >= min_score
        ]

    def _load_if_needed(self) -> None:
        if self._chunks is not None and self._embeddings is not None:
            return
        if not self.chunks_path.exists():
            raise RuntimeError("chunks.jsonl not found. Run ingest_documents first.")
        if not self.index_path.exists():
            raise RuntimeError("rag_index.npz not found. Run ingest_documents first.")
        with self.chunks_path.open("r", encoding="utf-8") as file:
            chunks = [json.loads(line) for line in file]
        with np.load(self.index_path) as data:
            embeddings = data["embeddings"]
        if len(chunks) != len(embeddings):
            raise RuntimeError("Chunk count and embedding count do not match.")
        self._chunks = chunks
        self._embeddings = embeddings
