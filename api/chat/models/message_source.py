from django.db import models

from chat.models.message import Message
from knowledge.models import DocumentChunk


class MessageSource(models.Model):
    class SelectionStatus(models.TextChoices):
        USED = "used", "Used in context"
        BELOW_RERANK_THRESHOLD = (
            "below_rerank_threshold",
            "Below rerank threshold",
        )
        OUTSIDE_RERANK_LIMIT = "outside_rerank_limit", "Outside rerank limit"
        OUTSIDE_SCORE_MARGIN = "outside_score_margin", "Outside score margin"

    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="sources",
    )
    document_chunk = models.ForeignKey(
        DocumentChunk,
        on_delete=models.PROTECT,
        related_name="message_sources",
    )
    position = models.PositiveIntegerField()
    embedding_score = models.FloatField()
    rerank_score = models.FloatField(null=True, blank=True)
    selection_status = models.CharField(
        max_length=32,
        choices=SelectionStatus.choices,
        default=SelectionStatus.USED,
    )

    class Meta:
        ordering = ["message_id", "position"]
        constraints = [
            models.UniqueConstraint(
                fields=["message", "document_chunk"],
                name="unique_message_source_chunk",
            ),
            models.UniqueConstraint(
                fields=["message", "position"],
                name="unique_message_source_position",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.message} - source {self.position}"
