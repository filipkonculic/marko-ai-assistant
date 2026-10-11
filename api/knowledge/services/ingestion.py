from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from django.db import transaction

from config.assistant_configuration import AssistantConfiguration
from knowledge.extraction import create_document_extractor
from knowledge.models import DocumentChunk, DocumentVersion, KnowledgeBaseIndex
from knowledge.processing import ChunkContent, chunk_document_sections
from knowledge.services.indexing import EmbeddingModel, build_vector_index
from knowledge.services.versioning import replace_chunks
from vector.base import VectorStore


@dataclass(frozen=True)
class CandidateIndexBuildResult:
    document_count: int
    chunk_count: int
    target_document_chunk_count: int


def extract_chunks(
    version: DocumentVersion,
    chunk_size: int,
) -> list[ChunkContent]:
    path = Path(version.file.path)
    extractor = create_document_extractor(Path(version.original_filename).suffix)
    document = extractor.extract(path)
    return chunk_document_sections(document, chunk_size=chunk_size)


def build_candidate_index(
    configuration: AssistantConfiguration,
    vector_store: VectorStore,
    candidate_index: KnowledgeBaseIndex,
    versions: Iterable[DocumentVersion],
    target_version: DocumentVersion | None,
    embedding_model: EmbeddingModel,
) -> CandidateIndexBuildResult:
    versions = list(versions)
    stored_chunks: list[DocumentChunk] = []
    target_document_chunk_count = 0
    extracted_versions = []

    for version in versions:
        chunks = extract_chunks(version, configuration.chunk_size)
        if not chunks:
            raise RuntimeError(
                f"Iz verzije dokumenta {version.pk} nije kreiran nijedan segment."
            )
        extracted_versions.append((version, chunks))

    with transaction.atomic():
        for version, chunks in extracted_versions:
            version_chunks = replace_chunks(version, chunks, candidate_index)
            stored_chunks.extend(version_chunks)
            if target_version is not None and version.pk == target_version.pk:
                target_document_chunk_count = len(version_chunks)

    build_vector_index(stored_chunks, vector_store, embedding_model)
    candidate_index.document_count = len(versions)
    candidate_index.chunk_count = len(stored_chunks)
    candidate_index.save(update_fields=["document_count", "chunk_count"])
    return CandidateIndexBuildResult(
        document_count=len(versions),
        chunk_count=len(stored_chunks),
        target_document_chunk_count=target_document_chunk_count,
    )
