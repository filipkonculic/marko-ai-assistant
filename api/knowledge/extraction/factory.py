from knowledge.extraction.base import DocumentExtractor
from knowledge.extraction.docx import DocxDocumentExtractor


def _normalize_file_type(file_type: str) -> str:
    return file_type.lower().lstrip(".")


def is_supported_document(file_type: str) -> bool:
    return _normalize_file_type(file_type) == "docx"


def create_document_extractor(file_type: str) -> DocumentExtractor:
    file_type = _normalize_file_type(file_type)
    if file_type == "docx":
        return DocxDocumentExtractor()
    raise ValueError(f"Document format {file_type!r} is not supported.")
