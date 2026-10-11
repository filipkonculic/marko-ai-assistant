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
    knowledge_base_index = models.ForeignKey(
        "knowledge.KnowledgeBaseIndex",
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    position = models.PositiveIntegerField()
    section_title = models.CharField(max_length=500, blank=True)
    text = models.TextField()
    content_hash = models.CharField(max_length=64)

    class Meta:
        ordering = ["document_version_id", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["knowledge_base_index", "document_version", "position"],
                name="unique_chunk_position_per_index_version",
            )
        ]
        indexes = [models.Index(fields=["content_hash"], name="chunk_content_hash_idx")]

    def __str__(self) -> str:
        return f"{self.document_version} - chunk {self.position}"
