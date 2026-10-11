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
    system_rules = models.TextField(blank=True)
    fallback_answer = models.TextField(blank=True)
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
    retrieval_top_k = models.PositiveIntegerField(null=True, blank=True)
    min_relevance_score = models.FloatField(null=True, blank=True)
    use_reranking = models.BooleanField(default=False)
    reranker_model = models.ForeignKey(
        "runtime_config.RerankerModel",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="configuration_revisions",
    )
    rerank_top_k = models.PositiveIntegerField(null=True, blank=True)
    min_rerank_score = models.FloatField(null=True, blank=True)
    use_rerank_score_margin = models.BooleanField(default=False)
    rerank_score_margin = models.FloatField(null=True, blank=True)
    embedding_model = models.ForeignKey(
        "runtime_config.EmbeddingModel",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="configuration_revisions",
    )
    chunk_size = models.PositiveIntegerField(null=True, blank=True)
    vector_store_implementation = models.SlugField(max_length=100, blank=True)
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
            models.CheckConstraint(
                condition=(
                    models.Q(retrieval_top_k__isnull=True)
                    | models.Q(retrieval_top_k__gt=0)
                ),
                name="revision_retrieval_top_k_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rerank_top_k__isnull=True)
                    | models.Q(rerank_top_k__gt=0)
                ),
                name="revision_rerank_top_k_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(chunk_size__isnull=True)
                    | models.Q(chunk_size__gt=0)
                ),
                name="revision_chunk_size_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rerank_top_k__isnull=True)
                    | models.Q(retrieval_top_k__isnull=True)
                    | models.Q(rerank_top_k__lte=models.F("retrieval_top_k"))
                ),
                name="revision_rerank_within_retrieval",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rerank_score_margin__isnull=True)
                    | models.Q(rerank_score_margin__gte=0)
                ),
                name="revision_rerank_margin_nonnegative",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(use_rerank_score_margin=False)
                    | models.Q(use_reranking=True)
                ),
                name="revision_margin_requires_reranking",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.configuration} (v{self.version})"
