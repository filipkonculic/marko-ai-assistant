from django.db import models


class KnowledgeBaseIndex(models.Model):
    class Status(models.TextChoices):
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"
        ARCHIVED = "archived", "Archived"

    knowledge_base = models.ForeignKey(
        "knowledge.KnowledgeBase",
        on_delete=models.CASCADE,
        related_name="indexes",
    )
    configuration_revision = models.ForeignKey(
        "runtime_config.ConfigurationRevision",
        on_delete=models.PROTECT,
        related_name="knowledge_base_indexes",
    )
    storage_identifier = models.CharField(max_length=255, unique=True)
    storage_metadata = models.JSONField(default=dict, blank=True)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.PROCESSING,
    )
    document_count = models.PositiveIntegerField(default=0)
    chunk_count = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["knowledge_base_id", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["knowledge_base"],
                condition=models.Q(status="processing"),
                name="unique_processing_index_per_knowledge_base",
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(status="processing")
                    | models.Q(completed_at__isnull=True)
                ),
                name="processing_index_not_completed",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(status="processing")
                    | models.Q(completed_at__isnull=False)
                ),
                name="finished_index_has_completion",
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(status="failed")
                    | ~models.Q(error_message="")
                ),
                name="failed_index_has_error",
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(status__in=["ready", "archived"])
                    | models.Q(error_message="")
                ),
                name="usable_index_has_no_error",
            ),
        ]

    def __str__(self) -> str:
        return self.storage_identifier
