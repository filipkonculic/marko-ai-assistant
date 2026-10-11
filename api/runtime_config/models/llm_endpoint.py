from django.db import models


class LLMEndpoint(models.Model):
    class CheckStatus(models.TextChoices):
        UNKNOWN = "unknown", "Unknown"
        AVAILABLE = "available", "Available"
        UNAVAILABLE = "unavailable", "Unavailable"

    name = models.CharField(max_length=255, unique=True)
    base_url = models.URLField(max_length=500)
    encrypted_api_key = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    last_check_status = models.CharField(
        max_length=16,
        choices=CheckStatus.choices,
        default=CheckStatus.UNKNOWN,
    )
    last_checked_at = models.DateTimeField(null=True, blank=True)
    last_check_error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self) -> str:
        return self.name

