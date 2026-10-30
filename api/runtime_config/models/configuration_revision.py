from django.conf import settings
from django.db import models


class ConfigurationRevision(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"
        ARCHIVED = "archived", "Archived"

    configuration = models.ForeignKey(
        "runtime_config.ConfigurationProfile",
        on_delete=models.CASCADE,
        related_name="revisions",
    )
    version = models.PositiveIntegerField()
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    based_on = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="derived_revisions",
    )
    llm_endpoint = models.ForeignKey(
        "runtime_config.LLMEndpoint",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="configuration_revisions",
    )
    llm_model_name = models.CharField(max_length=255, blank=True)
    llm_temperature = models.FloatField(null=True, blank=True)
    llm_max_tokens = models.PositiveIntegerField(null=True, blank=True)
    llm_timeout_seconds = models.PositiveIntegerField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_configuration_revisions",
    )
    activated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="activated_configuration_revisions",
    )
    activated_at = models.DateTimeField(null=True, blank=True)
    activation_error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["configuration_id", "-version"]
        constraints = [
            models.UniqueConstraint(
                fields=["configuration", "version"],
                name="unique_revision_version_per_configuration",
            ),
            models.UniqueConstraint(
                fields=["configuration"],
                condition=models.Q(status="draft"),
                name="unique_draft_revision_per_configuration",
            ),
            models.UniqueConstraint(
                fields=["configuration"],
                condition=models.Q(status="ready"),
                name="unique_ready_revision_per_configuration",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(llm_temperature__isnull=True)
                    | models.Q(llm_temperature__gte=0)
                ),
                name="revision_temperature_nonnegative",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(llm_max_tokens__isnull=True)
                    | models.Q(llm_max_tokens__gt=0)
                ),
                name="revision_max_tokens_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(llm_timeout_seconds__isnull=True)
                    | models.Q(llm_timeout_seconds__gt=0)
                ),
                name="revision_timeout_positive",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.configuration} (v{self.version})"
