from django.conf import settings
from django.db import models


class KnowledgeBaseDocument(models.Model):
    knowledge_base = models.ForeignKey(
        "knowledge.KnowledgeBase",
        on_delete=models.CASCADE,
        related_name="document_links",
    )
    document = models.ForeignKey(
        "knowledge.Document",
        on_delete=models.CASCADE,
        related_name="knowledge_base_links",
    )
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="added_knowledge_base_documents",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["knowledge_base_id", "document__title", "document_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["knowledge_base", "document"],
                name="unique_document_per_knowledge_base",
            )
        ]

    def __str__(self) -> str:
        return f"{self.knowledge_base} - {self.document}"

