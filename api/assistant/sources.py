from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class SourceSelectionStatus(StrEnum):
    USED = "used"
    BELOW_RERANK_THRESHOLD = "below_rerank_threshold"
    OUTSIDE_RERANK_LIMIT = "outside_rerank_limit"
    OUTSIDE_SCORE_MARGIN = "outside_score_margin"


@dataclass(frozen=True)
class AnswerSource:
    chunk_id: UUID
    document_title: str
    original_filename: str
    section_title: str
    embedding_score: float
    rerank_score: float | None
    selection_status: SourceSelectionStatus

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
                selection_status=chunk["selection_status"],
            )
        )
    return sources
