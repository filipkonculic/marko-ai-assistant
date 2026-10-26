from hashlib import sha256

from knowledge.models import DocumentChunk, DocumentVersion, KnowledgeBaseIndex
from knowledge.processing import ChunkContent


def replace_chunks(
    version: DocumentVersion,
    chunks: list[ChunkContent],
    knowledge_base_index: KnowledgeBaseIndex,
) -> list[DocumentChunk]:
    version.chunks.filter(knowledge_base_index=knowledge_base_index).delete()
    stored_chunks = [
        DocumentChunk(
            document_version=version,
            knowledge_base_index=knowledge_base_index,
            position=position,
            section_title=chunk.section_title,
            text=chunk.text,
            content_hash=sha256(chunk.text.encode("utf-8")).hexdigest(),
        )
        for position, chunk in enumerate(chunks)
    ]
    return DocumentChunk.objects.bulk_create(stored_chunks)


def set_current_version(version: DocumentVersion) -> None:
    DocumentVersion.objects.select_for_update().filter(
        document_id=version.document_id,
        is_current=True,
    ).exclude(pk=version.pk).update(is_current=False)
    version.is_current = True
    version.save(update_fields=["is_current"])
