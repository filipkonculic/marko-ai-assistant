from hashlib import sha256

from django.utils import timezone

from knowledge.exceptions import InvalidDocumentVersionStatusError
from knowledge.models import DocumentChunk, DocumentVersion
from knowledge.processing import ChunkContent


def mark_processing(version: DocumentVersion) -> None:
    updated = DocumentVersion.objects.filter(
        pk=version.pk,
        status__in=[
            DocumentVersion.Status.PENDING,
            DocumentVersion.Status.FAILED,
        ],
    ).update(
        status=DocumentVersion.Status.PROCESSING,
        processing_error="",
        processed_at=None,
    )
    if updated != 1:
        raise InvalidDocumentVersionStatusError(
            "Only pending or failed document versions can be processed."
        )
    version.status = DocumentVersion.Status.PROCESSING
    version.processing_error = ""
    version.processed_at = None


def replace_chunks(
    version: DocumentVersion,
    chunks: list[ChunkContent],
) -> list[DocumentChunk]:
    version.chunks.all().delete()
    stored_chunks = [
        DocumentChunk(
            document_version=version,
            position=position,
            section_title=chunk.section_title,
            text=chunk.text,
            content_hash=sha256(chunk.text.encode("utf-8")).hexdigest(),
        )
        for position, chunk in enumerate(chunks)
    ]
    return DocumentChunk.objects.bulk_create(stored_chunks)


def activate(version: DocumentVersion) -> None:
    DocumentVersion.objects.select_for_update().filter(
        document_id=version.document_id,
        is_active=True,
    ).exclude(pk=version.pk).update(is_active=False)
    version.status = DocumentVersion.Status.READY
    version.is_active = True
    version.processing_error = ""
    version.processed_at = timezone.now()
    version.save(
        update_fields=[
            "status",
            "is_active",
            "processing_error",
            "processed_at",
        ]
    )


def mark_failed(version: DocumentVersion, error: Exception) -> None:
    DocumentVersion.objects.filter(pk=version.pk).update(
        status=DocumentVersion.Status.FAILED,
        is_active=False,
        processing_error=str(error),
        processed_at=timezone.now(),
    )
