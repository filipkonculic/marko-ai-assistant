from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.db import models
from django.db.models import Q

from knowledge.models.document import Document


def document_version_upload_path(instance, filename: str) -> str:
    safe_filename = Path(filename).name
    return f"documents/{uuid4().hex}_{safe_filename}"


class DocumentVersion(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="versions",
    )
    version_number = models.PositiveIntegerField()
    file = models.FileField(upload_to=document_version_upload_path)
    original_filename = models.CharField(max_length=255)
    checksum = models.CharField(max_length=64)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PENDING,
    )
    is_active = models.BooleanField(default=False)
    processing_error = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_document_versions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["document_id", "-version_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["document", "version_number"],
                name="unique_document_version_number",
            ),
            models.UniqueConstraint(
                fields=["document", "checksum"],
                name="unique_document_version_checksum",
            ),
            models.UniqueConstraint(
                fields=["document"],
                condition=Q(is_active=True),
                name="unique_active_version_per_document",
            ),
        ]
        indexes = [models.Index(fields=["status"], name="doc_version_status_idx")]

    def __str__(self) -> str:
        return f"{self.document} (v{self.version_number})"
