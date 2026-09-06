from dataclasses import dataclass
from pathlib import Path

from sentence_transformers import SentenceTransformer

from config.assistant_configuration import AssistantConfiguration
from knowledge.chunking import chunk_docx_sections
from vector.base import VectorStore


@dataclass(frozen=True)
class IngestionResult:
    document_count: int
    chunk_count: int


def ingest_documents(
    configuration: AssistantConfiguration,
    vector_store: VectorStore,
    documents_dir: Path,
) -> IngestionResult:
    docx_files = sorted(documents_dir.glob("*.docx"))
    if not docx_files:
        raise RuntimeError(f"No .docx files found in {documents_dir}")

    all_chunks = []
    for docx_path in docx_files:
        all_chunks.extend(
            chunk_docx_sections(docx_path, chunk_size=configuration.chunk_size)
        )
    if not all_chunks:
        raise RuntimeError("No chunks were created from the .docx files.")

    model = SentenceTransformer(configuration.embedding_model_name)
    embeddings = model.encode(
        [item["text"] for item in all_chunks],
        normalize_embeddings=True,
        show_progress_bar=True,
    )
    vector_store.replace(all_chunks, embeddings)
    return IngestionResult(
        document_count=len(docx_files),
        chunk_count=len(all_chunks),
    )
