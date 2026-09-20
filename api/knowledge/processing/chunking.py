from dataclasses import dataclass

from knowledge.extraction.base import ExtractedDocument


@dataclass(frozen=True)
class ChunkContent:
    section_title: str
    text: str


def build_section_text(
    document_title: str,
    section_title: str,
    body_paragraphs: list[str],
) -> str:
    paragraphs = [
        f"Document: {document_title}",
        f"Section: {section_title}",
        "",
        *body_paragraphs,
    ]
    return "\n".join(paragraphs).strip()


def split_long_section(
    document_title: str,
    section_title: str,
    body_paragraphs: list[str],
    chunk_size: int,
) -> list[list[str]]:
    parts = []
    current = []
    for paragraph in body_paragraphs:
        candidate = current + [paragraph]
        candidate_text = build_section_text(document_title, section_title, candidate)
        if current and len(candidate_text) > chunk_size:
            parts.append(current)
            overlap = current[-1:]
            overlap_text = build_section_text(
                document_title,
                section_title,
                overlap + [paragraph],
            )
            current = overlap if len(overlap_text) <= chunk_size else []
        current.append(paragraph)
    if current:
        parts.append(current)
    return parts


def chunk_document_sections(
    document: ExtractedDocument,
    chunk_size: int,
) -> list[ChunkContent]:
    if not document.title or not document.sections:
        return []

    chunks = []
    for section in document.sections:
        section_parts = split_long_section(
            document.title,
            section.title,
            list(section.paragraphs),
            chunk_size=chunk_size,
        )
        for part_paragraphs in section_parts:
            chunks.append(
                ChunkContent(
                    section_title=section.title,
                    text=build_section_text(
                        document.title,
                        section.title,
                        part_paragraphs,
                    ),
                )
            )
    return chunks
