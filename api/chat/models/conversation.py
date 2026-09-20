from django.conf import settings
from django.db import models


class Conversation(models.Model):
    title = models.CharField(max_length=255, blank=True)
    icon = models.CharField(max_length=50, default="chat")
    icon_color = models.CharField(max_length=50, default="neutral")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_conversations",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-updated_at", "-id"]

    def __str__(self) -> str:
        return self.title or f"Conversation {self.pk}"
