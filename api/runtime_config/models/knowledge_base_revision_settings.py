from django.db import models


class KnowledgeBaseRevisionSettings(models.Model):
    revision = models.OneToOneField(
        "runtime_config.ConfigurationRevision",
        on_delete=models.CASCADE,
        related_name="knowledge_settings",
    )
    system_prompt = models.TextField(blank=True)
    fallback_answer = models.TextField(blank=True)
    embedding_model = models.ForeignKey(
        "runtime_config.EmbeddingModel",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="knowledge_revision_settings",
    )
    chunk_size = models.PositiveIntegerField(null=True, blank=True)
    vector_store_implementation = models.SlugField(max_length=100, blank=True)
    retrieval_top_k = models.PositiveIntegerField(null=True, blank=True)
    min_relevance_score = models.FloatField(null=True, blank=True)
    use_reranking = models.BooleanField(default=False)
    reranker_model = models.ForeignKey(
        "runtime_config.RerankerModel",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="knowledge_revision_settings",
    )
    rerank_top_k = models.PositiveIntegerField(null=True, blank=True)
    min_rerank_score = models.FloatField(null=True, blank=True)
    use_rerank_score_margin = models.BooleanField(default=False)
    rerank_score_margin = models.FloatField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(chunk_size__isnull=True) | models.Q(chunk_size__gt=0)
                ),
                name="knowledge_settings_chunk_size_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(retrieval_top_k__isnull=True)
                    | models.Q(retrieval_top_k__gt=0)
                ),
                name="knowledge_settings_retrieval_top_k_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rerank_top_k__isnull=True) | models.Q(rerank_top_k__gt=0)
                ),
                name="knowledge_settings_rerank_top_k_positive",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rerank_top_k__isnull=True)
                    | models.Q(retrieval_top_k__isnull=True)
                    | models.Q(rerank_top_k__lte=models.F("retrieval_top_k"))
                ),
                name="knowledge_settings_rerank_within_retrieval",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(rerank_score_margin__isnull=True)
                    | models.Q(rerank_score_margin__gte=0)
                ),
                name="knowledge_settings_rerank_margin_nonnegative",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(use_rerank_score_margin=False)
                    | models.Q(use_reranking=True)
                ),
                name="knowledge_settings_margin_requires_reranking",
            ),
        ]

    def __str__(self) -> str:
        return f"Knowledge settings for {self.revision}"
