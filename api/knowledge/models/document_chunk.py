import uuid

from django.db import models

from knowledge.models.document_version import DocumentVersion


class DocumentChunk(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document_version = models.ForeignKey(
        DocumentVersion,
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    position = models.PositiveIntegerField()
    section_title = models.CharField(max_length=500, blank=True)
    text = models.TextField()
    content_hash = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["document_version_id", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["document_version", "position"],
                name="unique_chunk_position_per_version",
            )
        ]
        indexes = [models.Index(fields=["content_hash"], name="chunk_content_hash_idx")]

    def __str__(self) -> str:
        return f"{self.document_version} - chunk {self.position}"
