from pathlib import Path

from docx import Document

from knowledge.extraction.base import (
    DocumentExtractor,
    DocumentSection,
    ExtractedDocument,
)


class DocxDocumentExtractor(DocumentExtractor):
    def extract(self, path: Path) -> ExtractedDocument:
        document = Document(path)
        paragraphs = [
            (paragraph.text.strip(), paragraph.style.name)
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]
        if not paragraphs:
            return ExtractedDocument(title="", sections=())

        sections = []
        current_title = None
        current_paragraphs = []

        for text, style_name in paragraphs[1:]:
            if style_name == "Heading 1":
                if current_title:
                    sections.append(
                        DocumentSection(
                            title=current_title,
                            paragraphs=tuple(current_paragraphs),
                        )
                    )
                current_title = text
                current_paragraphs = []
            elif current_title:
                current_paragraphs.append(text)

        if current_title:
            sections.append(
                DocumentSection(
                    title=current_title,
                    paragraphs=tuple(current_paragraphs),
                )
            )

        return ExtractedDocument(
            title=paragraphs[0][0],
            sections=tuple(sections),
        )
