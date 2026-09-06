from pathlib import Path

from docx import Document


def extract_docx_paragraphs(path: Path) -> list[tuple[str, str]]:
    document = Document(path)
    paragraphs = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            paragraphs.append((text, paragraph.style.name))
    return paragraphs

