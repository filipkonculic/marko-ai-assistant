from django.conf import settings
from django.db import models

from chat.models.message import Message


class MessageFeedback(models.Model):
    class Rating(models.TextChoices):
        LIKE = "like", "Like"
        DISLIKE = "dislike", "Dislike"

    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="feedback_entries",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="message_feedback_entries",
    )
    rating = models.CharField(max_length=8, choices=Rating.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["message", "user"],
                name="unique_message_feedback_per_user",
            ),
            models.CheckConstraint(
                condition=models.Q(rating__in=["like", "dislike"]),
                name="valid_message_feedback_rating",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.message} - {self.user} - {self.rating}"
