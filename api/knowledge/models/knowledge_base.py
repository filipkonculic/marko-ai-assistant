from django.db import models


class KnowledgeBase(models.Model):
    functionality = models.OneToOneField(
        "runtime_config.Functionality",
        on_delete=models.CASCADE,
        related_name="knowledge_base",
    )
    documents = models.ManyToManyField(
        "knowledge.Document",
        through="knowledge.KnowledgeBaseDocument",
        related_name="knowledge_bases",
    )
    active_index = models.ForeignKey(
        "knowledge.KnowledgeBaseIndex",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="active_for_knowledge_bases",
    )

    def __str__(self) -> str:
        return f"Baza znanja: {self.functionality}"
