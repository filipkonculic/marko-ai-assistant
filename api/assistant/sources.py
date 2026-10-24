from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class AnswerSource:
    chunk_id: UUID
    document_title: str
    original_filename: str
    section_title: str
    embedding_score: float
    rerank_score: float | None

    @property
    def label(self) -> str:
        if self.section_title:
            return f"{self.document_title} - {self.section_title}"
        return self.document_title


def get_chunk_sources(chunks: list[dict]) -> list[AnswerSource]:
    sources = []
    seen = set()
    for chunk in chunks:
        chunk_id = UUID(chunk["chunk_id"])
        if chunk_id in seen:
            continue
        seen.add(chunk_id)
        sources.append(
            AnswerSource(
                chunk_id=chunk_id,
                document_title=chunk["document_title"],
                original_filename=chunk["source_document"],
                section_title=chunk["section_title"],
                embedding_score=chunk["embedding_score"],
                rerank_score=chunk.get("rerank_score"),
            )
        )
    return sources
