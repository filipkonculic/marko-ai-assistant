from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from django.db import transaction

from config.assistant_configuration import AssistantConfiguration
from knowledge.extraction import create_document_extractor
from knowledge.models import DocumentVersion
from knowledge.processing import ChunkContent, chunk_document_sections
from knowledge.services.indexing import (
    EmbeddingModel,
    create_embedding_model,
    rebuild_vector_index,
)
from knowledge.services.versioning import (
    activate,
    mark_failed,
    mark_processing,
    replace_chunks,
)
from vector.base import VectorStore


@dataclass(frozen=True)
class DocumentIngestionResult:
    version_id: int
    chunk_count: int


@dataclass(frozen=True)
class IngestionResult:
    document_count: int
    chunk_count: int


def extract_chunks(
    version: DocumentVersion,
    chunk_size: int,
) -> list[ChunkContent]:
    path = Path(version.file.path)
    extractor = create_document_extractor(Path(version.original_filename).suffix)
    document = extractor.extract(path)
    return chunk_document_sections(document, chunk_size=chunk_size)


def ingest_document_version(
    configuration: AssistantConfiguration,
    vector_store: VectorStore,
    version: DocumentVersion,
    embedding_model: EmbeddingModel | None = None,
) -> DocumentIngestionResult:
    embedding_model = embedding_model or create_embedding_model(
        configuration.embedding_model_name
    )
    mark_processing(version)
    try:
        chunks = extract_chunks(version, configuration.chunk_size)
        if not chunks:
            raise RuntimeError("No chunks were created from the document.")

        with transaction.atomic():
            stored_chunks = replace_chunks(version, chunks)

        rebuild_vector_index(version, vector_store, embedding_model)

        with transaction.atomic():
            activate(version)

        return DocumentIngestionResult(
            version_id=version.pk,
            chunk_count=len(stored_chunks),
        )
    except Exception as error:
        mark_failed(version, error)
        raise


def ingest_documents(
    configuration: AssistantConfiguration,
    vector_store: VectorStore,
    versions: Iterable[DocumentVersion],
) -> IngestionResult:
    embedding_model = create_embedding_model(configuration.embedding_model_name)
    results = [
        ingest_document_version(
            configuration,
            vector_store,
            version,
            embedding_model=embedding_model,
        )
        for version in versions
    ]
    return IngestionResult(
        document_count=len(results),
        chunk_count=sum(result.chunk_count for result in results),
    )
