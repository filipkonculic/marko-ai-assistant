from django.conf import settings
from django.db import models
from django.db.models import Q

from chat.models.conversation import Conversation


class Message(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"
        SYSTEM = "system", "System"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    class FallbackReason(models.TextChoices):
        NO_RETRIEVAL_RESULTS = "no_retrieval_results", "No retrieval results"
        NO_RERANK_RESULTS = "no_rerank_results", "No rerank results"
        MODEL_FALLBACK = "model_fallback", "Model fallback"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    functionality = models.ForeignKey(
        "runtime_config.Functionality",
        on_delete=models.PROTECT,
        related_name="messages",
    )
    configuration_revision = models.ForeignKey(
        "runtime_config.ConfigurationRevision",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="messages",
    )
    knowledge_base_index = models.ForeignKey(
        "knowledge.KnowledgeBaseIndex",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="messages",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="conversation_messages",
    )
    role = models.CharField(max_length=16, choices=Role.choices)
    content = models.TextField()
    sequence_number = models.PositiveIntegerField()
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.COMPLETED,
    )
    error_code = models.CharField(max_length=100, blank=True)
    fallback_reason = models.CharField(
        max_length=32,
        choices=FallbackReason.choices,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["conversation_id", "sequence_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["conversation", "sequence_number"],
                name="unique_message_sequence_per_conversation",
            ),
            models.CheckConstraint(
                condition=(Q(role="user", author__isnull=False) | ~Q(role="user")),
                name="user_message_requires_author",
            ),
            models.CheckConstraint(
                condition=(
                    ~Q(role="assistant") | Q(configuration_revision__isnull=False)
                ),
                name="assistant_message_requires_configuration_revision",
            ),
            models.CheckConstraint(
                condition=(
                    ~Q(role="assistant") | Q(knowledge_base_index__isnull=False)
                ),
                name="assistant_message_requires_knowledge_base_index",
            ),
            models.CheckConstraint(
                condition=(~Q(status="failed") | ~Q(error_code="")),
                name="failed_message_has_error_code",
            ),
            models.CheckConstraint(
                condition=(Q(status="failed") | Q(error_code="")),
                name="nonfailed_message_has_no_error_code",
            ),
            models.CheckConstraint(
                condition=(
                    Q(status="pending", completed_at__isnull=True)
                    | Q(status__in=["completed", "failed"], completed_at__isnull=False)
                ),
                name="message_completion_matches_status",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.conversation} - message {self.sequence_number}"
