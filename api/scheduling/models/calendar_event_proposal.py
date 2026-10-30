from uuid import uuid4

from django.conf import settings
from django.db import models


class CalendarEventProposal(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SUBMITTING = "submitting", "Submitting"
        CREATED = "created", "Created"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="calendar_event_proposals",
    )
    request_message = models.OneToOneField(
        "chat.Message",
        on_delete=models.PROTECT,
        related_name="calendar_event_request_proposal",
    )
    response_message = models.OneToOneField(
        "chat.Message",
        on_delete=models.PROTECT,
        related_name="calendar_event_proposal",
    )
    configuration_revision = models.ForeignKey(
        "runtime_config.ConfigurationRevision",
        on_delete=models.PROTECT,
        related_name="calendar_event_proposals",
    )
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=500, blank=True)
    is_all_day = models.BooleanField(default=False)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    timezone = models.CharField(max_length=64)
    initial_values = models.JSONField(default=dict)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    external_uid = models.UUIDField(default=uuid4, unique=True, editable=False)
    external_url = models.URLField(max_length=1000, blank=True)
    destination_calendar_display_name = models.CharField(max_length=255, blank=True)
    error_code = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(starts_at__isnull=True, ends_at__isnull=True)
                    | models.Q(starts_at__isnull=False, ends_at__isnull=False)
                ),
                name="calendar_proposal_timed_values_paired",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(starts_on__isnull=True, ends_on__isnull=True)
                    | models.Q(starts_on__isnull=False, ends_on__isnull=False)
                ),
                name="calendar_proposal_all_day_values_paired",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(
                        is_all_day=True,
                        starts_at__isnull=True,
                        ends_at__isnull=True,
                    )
                    | models.Q(
                        is_all_day=False,
                        starts_on__isnull=True,
                        ends_on__isnull=True,
                    )
                ),
                name="calendar_proposal_time_kind_matches_values",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(starts_at__isnull=True)
                    | models.Q(ends_at__gt=models.F("starts_at"))
                ),
                name="calendar_proposal_timed_end_after_start",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(starts_on__isnull=True)
                    | models.Q(ends_on__gt=models.F("starts_on"))
                ),
                name="calendar_proposal_all_day_end_after_start",
            ),
        ]

    def __str__(self) -> str:
        return self.title or f"Calendar event proposal {self.pk}"
