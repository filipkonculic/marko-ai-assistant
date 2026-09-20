from hashlib import sha256
from pathlib import Path

from django.db import transaction
from django.db.models import Max

from knowledge.exceptions import (
    DuplicateDocumentVersionError,
    UnsupportedDocumentFormatError,
)
from knowledge.extraction import is_supported_document
from knowledge.models import Document, DocumentVersion


def _calculate_checksum(uploaded_file) -> str:
    digest = sha256()
    for chunk in uploaded_file.chunks():
        digest.update(chunk)
    uploaded_file.seek(0)
    return digest.hexdigest()


@transaction.atomic
def create_document_version(
    document: Document,
    uploaded_file,
    created_by,
) -> DocumentVersion:
    original_filename = Path(uploaded_file.name).name
    file_type = Path(original_filename).suffix
    if not is_supported_document(file_type):
        raise UnsupportedDocumentFormatError(
            f"Document format {file_type!r} is not supported."
        )

    checksum = _calculate_checksum(uploaded_file)
    locked_document = Document.objects.select_for_update().get(pk=document.pk)
    if locked_document.versions.filter(checksum=checksum).exists():
        raise DuplicateDocumentVersionError(
            "This file has already been uploaded for the document."
        )

    latest_version = locked_document.versions.aggregate(
        maximum=Max("version_number")
    )["maximum"]
    return DocumentVersion.objects.create(
        document=locked_document,
        version_number=(latest_version or 0) + 1,
        file=uploaded_file,
        original_filename=original_filename,
        checksum=checksum,
        created_by=created_by,
    )
