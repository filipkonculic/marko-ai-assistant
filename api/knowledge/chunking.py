from pathlib import Path

from knowledge.documents import extract_docx_paragraphs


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


def chunk_docx_sections(path: Path, chunk_size: int) -> list[dict]:
    paragraphs = extract_docx_paragraphs(path)
    if not paragraphs:
        return []

    document_title = paragraphs[0][0]
    sections = []
    current_title = None
    current_body_paragraphs = []

    for text, style_name in paragraphs[1:]:
        if style_name == "Heading 1":
            if current_title:
                sections.append((current_title, current_body_paragraphs))
            current_title = text
            current_body_paragraphs = []
            continue
        if current_title:
            current_body_paragraphs.append(text)

    if current_title:
        sections.append((current_title, current_body_paragraphs))

    chunks = []
    for section_index, (section_title, body_paragraphs) in enumerate(sections):
        section_parts = split_long_section(
            document_title,
            section_title,
            body_paragraphs,
            chunk_size=chunk_size,
        )
        for part_index, part_paragraphs in enumerate(section_parts):
            chunks.append(
                {
                    "chunk_id": (
                        f"{path.stem}::section_{section_index}::part_{part_index}"
                    ),
                    "source_document": path.name,
                    "document_title": document_title,
                    "section_title": section_title,
                    "text": build_section_text(
                        document_title,
                        section_title,
                        part_paragraphs,
                    ),
                }
            )
    return chunks

