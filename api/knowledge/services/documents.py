from hashlib import sha256
from pathlib import Path
from typing import Any

from django.core.files.uploadedfile import UploadedFile
from django.db import DatabaseError, transaction
from django.db.models import Max

from accounts.models import User
from knowledge.exceptions import (
    DocumentInUseError,
    DuplicateDocumentVersionError,
    KnowledgeBaseBusyError,
    UnsupportedDocumentFormatError,
)
from knowledge.extraction import is_supported_document
from knowledge.models import (
    Document,
    DocumentVersion,
    KnowledgeBase,
    KnowledgeBaseIndex,
)


@transaction.atomic
def create_document(validated_data: dict[str, Any], created_by: User) -> Document:
    values = dict(validated_data)
    allowed_groups = values.pop("allowed_groups", [])
    document = Document.objects.create(created_by=created_by, **values)
    document.allowed_groups.set(allowed_groups)
    return document


@transaction.atomic
def update_document(document: Document, changes: dict) -> Document:
    locked_document = Document.objects.select_for_update().get(pk=document.pk)
    knowledge_bases = list(
        KnowledgeBase.objects.select_for_update()
        .filter(documents=locked_document)
        .order_by("pk")
    )
    if any(
        knowledge_base.indexes.filter(
            status=KnowledgeBaseIndex.Status.PROCESSING
        ).exists()
        for knowledge_base in knowledge_bases
    ):
        raise KnowledgeBaseBusyError(
            "Dokument nije moguće mijenjati dok se baza znanja ponovo izgrađuje."
        )
    values = dict(changes)
    allowed_groups = values.pop("allowed_groups", None)
    for field, value in values.items():
        setattr(locked_document, field, value)
    if values:
        locked_document.save(update_fields=[*sorted(values), "updated_at"])
    if allowed_groups is not None:
        locked_document.allowed_groups.set(allowed_groups)
    return locked_document


@transaction.atomic
def archive_document(document: Document) -> None:
    locked_document = Document.objects.select_for_update().get(pk=document.pk)
    functionality_codes = list(
        locked_document.knowledge_base_links.order_by(
            "knowledge_base__functionality__code"
        ).values_list("knowledge_base__functionality__code", flat=True)
    )
    if functionality_codes:
        raise DocumentInUseError(
            "Dokument je prvo potrebno ukloniti iz funkcionalnosti: "
            + ", ".join(functionality_codes)
            + "."
        )
    locked_document.is_active = False
    locked_document.save(update_fields=["is_active", "updated_at"])


def _calculate_checksum(uploaded_file) -> str:
    digest = sha256()
    for chunk in uploaded_file.chunks():
        digest.update(chunk)
    uploaded_file.seek(0)
    return digest.hexdigest()


@transaction.atomic
def create_document_version(
    document: Document,
    uploaded_file: UploadedFile,
    created_by: User,
) -> DocumentVersion:
    original_filename = Path(uploaded_file.name).name
    file_type = Path(original_filename).suffix
    if not is_supported_document(file_type):
        raise UnsupportedDocumentFormatError(
            f"Format dokumenta {file_type!r} nije podržan."
        )

    checksum = _calculate_checksum(uploaded_file)
    locked_document = Document.objects.select_for_update().get(pk=document.pk)
    if locked_document.versions.filter(checksum=checksum).exists():
        raise DuplicateDocumentVersionError(
            "Ovaj fajl je već dodat kao verzija dokumenta."
        )

    latest_version = locked_document.versions.aggregate(maximum=Max("version_number"))[
        "maximum"
    ]
    version = DocumentVersion(
        document=locked_document,
        version_number=(latest_version or 0) + 1,
        file=uploaded_file,
        original_filename=original_filename,
        checksum=checksum,
        is_current=latest_version is None,
        created_by=created_by,
    )
    try:
        version.save(force_insert=True)
    except DatabaseError:
        if version.file._committed:
            version.file.delete(save=False)
        raise
    return version
