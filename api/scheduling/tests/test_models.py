from datetime import date, datetime, timedelta

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from chat.models import Conversation, ConversationParticipant, Message
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    Functionality,
    LLMEndpoint,
)
from runtime_config.tests.factories import create_user
from scheduling.models import (
    CalendarEventProposal,
    NextcloudCalendarAccount,
)


class NextcloudCalendarAccountModelTests(TestCase):
    def test_calendar_functionality_is_enabled_without_knowledge_base(self):
        functionality = Functionality.objects.get(code="calendar")

        self.assertTrue(functionality.is_active)
        self.assertFalse(functionality.uses_knowledge_base)

    def test_user_has_at_most_one_calendar_account(self):
        user = create_user(suffix="calendar-account")
        NextcloudCalendarAccount.objects.create(
            user=user,
            username="calendar-user",
        )

        with self.assertRaises(IntegrityError), transaction.atomic():
            NextcloudCalendarAccount.objects.create(
                user=user,
                username="second-account",
            )

    def test_account_is_deleted_with_user(self):
        user = create_user(suffix="calendar-account-cascade")
        account = NextcloudCalendarAccount.objects.create(
            user=user,
            username="calendar-user",
        )

        user.delete()

        self.assertFalse(
            NextcloudCalendarAccount.objects.filter(pk=account.pk).exists()
        )


class CalendarEventProposalModelTests(TestCase):
    def setUp(self):
        self.user = create_user(suffix="calendar-proposal")
        self.functionality = Functionality.objects.create(
            code="calendar-proposal-test",
            name="Calendar proposal test",
            uses_knowledge_base=False,
        )
        self.profile = ConfigurationProfile.objects.create(
            functionality=self.functionality,
            name="Calendar profile",
        )
        endpoint = LLMEndpoint.objects.create(
            name="Calendar endpoint",
            base_url="http://llm.example.test/v1",
        )
        self.revision = ConfigurationRevision.objects.create(
            configuration=self.profile,
            version=1,
            status=ConfigurationRevision.Status.READY,
            llm_endpoint=endpoint,
            llm_model_name="calendar-model",
            llm_temperature=0.1,
            llm_max_tokens=256,
            llm_timeout_seconds=30,
            created_by=self.user,
        )
        self.profile.current_revision = self.revision
        self.profile.save(update_fields=["current_revision"])
        self.functionality.active_configuration = self.profile
        self.functionality.save(update_fields=["active_configuration"])
        conversation = Conversation.objects.create(created_by=self.user)
        ConversationParticipant.objects.create(
            conversation=conversation,
            user=self.user,
        )
        now = timezone.now()
        self.request_message = Message.objects.create(
            conversation=conversation,
            functionality=self.functionality,
            author=self.user,
            role=Message.Role.USER,
            content="Sastanak sutra",
            sequence_number=1,
            status=Message.Status.COMPLETED,
            completed_at=now,
        )
        self.response_message = Message.objects.create(
            conversation=conversation,
            functionality=self.functionality,
            configuration_revision=self.revision,
            role=Message.Role.ASSISTANT,
            content="",
            sequence_number=2,
            status=Message.Status.COMPLETED,
            completed_at=now,
        )

    def create_proposal(self, **overrides):
        values = {
            "user": self.user,
            "request_message": self.request_message,
            "response_message": self.response_message,
            "configuration_revision": self.revision,
            "timezone": "Europe/Warsaw",
        }
        values.update(overrides)
        return CalendarEventProposal.objects.create(**values)

    def test_incomplete_draft_is_allowed(self):
        proposal = self.create_proposal()

        self.assertEqual(proposal.status, CalendarEventProposal.Status.DRAFT)
        self.assertEqual(proposal.title, "")
        self.assertIsNone(proposal.starts_at)
        self.assertIsNone(proposal.starts_on)
        self.assertIsNotNone(proposal.external_uid)

    def test_timed_event_requires_paired_ordered_values(self):
        starts_at = timezone.make_aware(datetime(2026, 10, 28, 9, 0))

        with self.assertRaises(IntegrityError), transaction.atomic():
            self.create_proposal(starts_at=starts_at)

        with self.assertRaises(IntegrityError), transaction.atomic():
            self.create_proposal(
                starts_at=starts_at,
                ends_at=starts_at - timedelta(minutes=1),
            )

    def test_all_day_event_uses_exclusive_ordered_dates(self):
        proposal = self.create_proposal(
            is_all_day=True,
            starts_on=date(2026, 10, 28),
            ends_on=date(2026, 10, 29),
        )

        self.assertEqual(proposal.starts_on, date(2026, 10, 28))
        self.assertEqual(proposal.ends_on, date(2026, 10, 29))

        with self.assertRaises(IntegrityError), transaction.atomic():
            self.create_proposal(
                is_all_day=True,
                starts_on=date(2026, 10, 28),
                ends_on=date(2026, 10, 28),
            )

    def test_all_day_event_rejects_timed_values(self):
        starts_at = timezone.make_aware(datetime(2026, 10, 28, 9, 0))

        with self.assertRaises(IntegrityError), transaction.atomic():
            self.create_proposal(
                is_all_day=True,
                starts_at=starts_at,
                ends_at=starts_at + timedelta(hours=1),
            )

    def test_messages_are_protected_by_proposal_audit_history(self):
        self.create_proposal()

        with self.assertRaises(ProtectedError):
            self.response_message.delete()
