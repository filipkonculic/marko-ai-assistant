from django.conf import settings
from django.db import models


class NextcloudCalendarAccount(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="nextcloud_calendar_account",
    )
    username = models.CharField(max_length=255)
    encrypted_app_password = models.TextField(blank=True)
    calendar_url = models.URLField(max_length=1000)
    calendar_display_name = models.CharField(max_length=255)

    class Meta:
        ordering = ["user_id"]

    def __str__(self) -> str:
        return f"Nextcloud calendar account for {self.user}"
