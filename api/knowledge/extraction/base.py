from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DocumentSection:
    title: str
    paragraphs: tuple[str, ...]


@dataclass(frozen=True)
class ExtractedDocument:
    title: str
    sections: tuple[DocumentSection, ...]


class DocumentExtractor(ABC):
    """File-format-neutral interface for extracting structured document text."""

    @abstractmethod
    def extract(self, path: Path) -> ExtractedDocument:
        """Extract a title and sections from the supplied document."""
        raise NotImplementedError
