from datetime import timedelta
from unittest.mock import patch

from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from chat.models import Message, MessageFeedback
from chat.services import create_conversation
from common.encryption import encrypt_secret
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    Functionality,
    LLMEndpoint,
)
from runtime_config.tests.factories import create_user
from scheduling.exceptions import NextcloudUnavailableError
from scheduling.models import CalendarEventProposal, NextcloudCalendarAccount


@override_settings(NEXTCLOUD_BASE_URL="http://nextcloud.test")
class CalendarProposalWorkflowTests(APITestCase):
    def setUp(self):
        self.user = create_user(suffix="proposal-api")
        self.other_user = create_user(suffix="proposal-api-other")
        self.client.force_authenticate(self.user)
        self.functionality = Functionality.objects.get(code="calendar")
        profile = ConfigurationProfile.objects.create(
            functionality=self.functionality,
            name="Proposal API profile",
        )
        endpoint = LLMEndpoint.objects.create(
            name="Proposal API endpoint",
            base_url="http://llm.example.test/v1",
        )
        self.revision = ConfigurationRevision.objects.create(
            configuration=profile,
            version=1,
            status=ConfigurationRevision.Status.READY,
            llm_endpoint=endpoint,
            llm_model_name="calendar-model",
            created_by=self.user,
        )
        conversation = create_conversation(self.user)
        request_message = Message.objects.create(
            conversation=conversation,
            functionality=self.functionality,
            author=self.user,
            role=Message.Role.USER,
            content="Sastanak sutra u devet",
            sequence_number=1,
            status=Message.Status.COMPLETED,
            completed_at=timezone.now(),
        )
        response_message = Message.objects.create(
            conversation=conversation,
            functionality=self.functionality,
            configuration_revision=self.revision,
            role=Message.Role.ASSISTANT,
            sequence_number=2,
            status=Message.Status.COMPLETED,
            completed_at=timezone.now(),
        )
        starts_at = timezone.now() + timedelta(days=1)
        self.proposal = CalendarEventProposal.objects.create(
            user=self.user,
            request_message=request_message,
            response_message=response_message,
            configuration_revision=self.revision,
            title="Sastanak",
            is_all_day=False,
            starts_at=starts_at,
            ends_at=starts_at + timedelta(hours=1),
            timezone="Europe/Warsaw",
            initial_values={
                "title": "Sastanak",
                "is_all_day": False,
                "starts_at": starts_at.isoformat(),
            },
        )
        NextcloudCalendarAccount.objects.create(
            user=self.user,
            username="calendar-user",
            encrypted_app_password=encrypt_secret("app-password"),
            calendar_url="http://nextcloud.test/calendars/user/personal/",
            calendar_display_name="Personal",
        )

    def _url(self, action=""):
        name = "calendar-proposal-detail"
        if action:
            name = f"calendar-proposal-{action}"
        return reverse(name, args=[self.proposal.pk])

    def test_owner_can_update_draft(self):
        response = self.client.patch(
            self._url(),
            {"title": "Izmijenjeni sastanak", "location": "Sala 2"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.title, "Izmijenjeni sastanak")
        self.assertEqual(self.proposal.location, "Sala 2")

    def test_other_user_cannot_access_proposal(self):
        self.client.force_authenticate(self.other_user)

        response = self.client.patch(
            self._url(),
            {"title": "Nedozvoljeno"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    @patch("scheduling.services.proposal_workflow.create_calendar_event")
    def test_confirm_creates_event_once(self, create_event):
        create_event.return_value = "http://nextcloud.test/event.ics"

        response = self.client.post(self._url("confirm"), format="json")
        repeated = self.client.post(self._url("confirm"), format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], CalendarEventProposal.Status.CREATED)
        self.assertEqual(repeated.status_code, status.HTTP_409_CONFLICT)
        create_event.assert_called_once()
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.status, CalendarEventProposal.Status.CREATED)
        self.assertEqual(
            self.proposal.external_url,
            "http://nextcloud.test/event.ics",
        )
        self.assertEqual(
            self.proposal.destination_calendar_display_name,
            "Personal",
        )
        self.assertNotIn("destination_calendar_display_name", response.data)
        self.assertNotIn("initial_values", response.data)

    def test_feedback_detail_exposes_initial_values(self):
        self.user.is_staff = True
        self.user.save(update_fields=["is_staff"])
        feedback = MessageFeedback.objects.create(
            message=self.proposal.response_message,
            user=self.user,
            rating=MessageFeedback.Rating.LIKE,
        )

        response = self.client.get(
            reverse("feedback-detail", kwargs={"feedback_id": feedback.pk})
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["calendar_proposal"]["initial_values"],
            self.proposal.initial_values,
        )

    @patch("scheduling.services.proposal_workflow.create_calendar_event")
    def test_nextcloud_failure_marks_proposal_failed(self, create_event):
        create_event.side_effect = NextcloudUnavailableError("Nextcloud nije dostupan")

        response = self.client.post(self._url("confirm"), format="json")

        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.status, CalendarEventProposal.Status.FAILED)
        self.assertEqual(self.proposal.error_code, "NextcloudUnavailableError")
        self.assertEqual(self.proposal.destination_calendar_display_name, "")

    def test_incomplete_proposal_cannot_be_confirmed(self):
        self.proposal.starts_at = None
        self.proposal.ends_at = None
        self.proposal.save(update_fields=["starts_at", "ends_at"])

        response = self.client.post(self._url("confirm"), format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.status, CalendarEventProposal.Status.DRAFT)

    def test_proposal_without_title_cannot_be_confirmed(self):
        self.proposal.title = ""
        self.proposal.save(update_fields=["title"])

        response = self.client.post(self._url("confirm"), format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.status, CalendarEventProposal.Status.DRAFT)

    def test_missing_account_keeps_proposal_editable(self):
        NextcloudCalendarAccount.objects.filter(user=self.user).delete()

        response = self.client.post(self._url("confirm"), format="json")

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.status, CalendarEventProposal.Status.DRAFT)

    def test_foreign_calendar_url_is_rejected_before_credentials_are_used(self):
        account = NextcloudCalendarAccount.objects.get(user=self.user)
        account.calendar_url = "http://other.test/calendars/personal/"
        account.save(update_fields=["calendar_url"])

        response = self.client.post(self._url("confirm"), format="json")

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.status, CalendarEventProposal.Status.DRAFT)

    def test_cancelled_proposal_cannot_be_updated(self):
        cancelled = self.client.post(self._url("cancel"), format="json")
        updated = self.client.patch(
            self._url(),
            {"title": "Prekasno"},
            format="json",
        )

        self.assertEqual(cancelled.status_code, status.HTTP_200_OK)
        self.assertEqual(
            cancelled.data["status"], CalendarEventProposal.Status.CANCELLED
        )
        self.assertEqual(updated.status_code, status.HTTP_409_CONFLICT)
