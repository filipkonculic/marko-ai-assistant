import json
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.test import TestCase

from assistant.exceptions import LanguageModelResponseError
from chat.execution import build_message_execution
from chat.models import Message
from chat.serializers import MessageSerializer
from chat.services import create_conversation, send_message
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    Functionality,
    LLMEndpoint,
)
from runtime_config.tests.factories import create_user
from scheduling.models import CalendarEventProposal, NextcloudCalendarAccount
from scheduling.services.proposals import (
    CalendarAssistantService,
    create_calendar_proposal,
)


class CalendarMessageWorkflowTests(TestCase):
    def setUp(self):
        self.user = create_user(suffix="calendar-message")
        self.functionality = Functionality.objects.get(code="calendar")
        self.functionality.is_active = True
        self.functionality.uses_knowledge_base = False
        self.functionality.save(update_fields=["is_active", "uses_knowledge_base"])
        profile = ConfigurationProfile.objects.create(
            functionality=self.functionality,
            name="Calendar profile",
        )
        endpoint = LLMEndpoint.objects.create(
            name="Calendar endpoint",
            base_url="http://llm.example.test/v1",
        )
        self.revision = ConfigurationRevision.objects.create(
            configuration=profile,
            version=1,
            status=ConfigurationRevision.Status.READY,
            llm_endpoint=endpoint,
            llm_model_name="calendar-model",
            llm_temperature=0.1,
            llm_max_tokens=256,
            llm_timeout_seconds=30,
            created_by=self.user,
        )
        profile.current_revision = self.revision
        profile.save(update_fields=["current_revision"])
        self.functionality.active_configuration = profile
        self.functionality.save(update_fields=["active_configuration"])
        NextcloudCalendarAccount.objects.create(
            user=self.user,
            username="calendar-user",
            encrypted_app_password="encrypted",
            calendar_url="http://nextcloud/calendars/user/personal/",
            calendar_display_name="Personal",
        )
        self.conversation = create_conversation(self.user)
        self.runtime = SimpleNamespace(
            configuration_revision_id=self.revision.pk,
            knowledge_base_index_id=None,
        )

    def test_message_creates_draft_proposal_and_empty_assistant_message(self):
        generator = Mock()
        generator.generate.return_value = json.dumps(
            {
                "title": "Planiranje",
                "description": "Sedmični plan",
                "location": "Sala 1",
                "is_all_day": False,
                "starts_at": "2026-10-28T09:00:00+01:00",
                "ends_at": None,
                "starts_on": None,
                "ends_on": None,
            }
        )
        assistant = CalendarAssistantService(self.revision, generator)

        exchange = send_message(
            self.conversation,
            self.user,
            "Zakaži planiranje sutra u devet",
            self.functionality,
            self.runtime,
            assistant,
            create_calendar_proposal,
        )

        proposal = CalendarEventProposal.objects.get(
            response_message=exchange.assistant_message
        )
        self.assertEqual(exchange.assistant_message.content, "")
        self.assertEqual(exchange.assistant_message.status, Message.Status.COMPLETED)
        self.assertEqual(proposal.title, "Planiranje")
        self.assertEqual(proposal.status, CalendarEventProposal.Status.DRAFT)
        self.assertEqual(proposal.ends_at - proposal.starts_at, timedelta(hours=1))
        self.assertEqual(
            proposal.initial_values,
            {
                "title": "Planiranje",
                "description": "Sedmični plan",
                "location": "Sala 1",
                "is_all_day": False,
                "starts_at": "2026-10-28T09:00:00+01:00",
                "ends_at": None,
                "starts_on": None,
                "ends_on": None,
            },
        )
        serialized = MessageSerializer(exchange.assistant_message).data
        self.assertEqual(serialized["calendar_proposal"]["id"], proposal.pk)
        self.assertNotIn("initial_values", serialized["calendar_proposal"])
        self.assertNotIn(
            "destination_calendar_display_name",
            serialized["calendar_proposal"],
        )

    @patch("scheduling.services.execution.create_language_model_client")
    def test_message_execution_uses_calendar_implementation(self, create_client):
        execution = build_message_execution(self.functionality)

        self.assertEqual(
            execution.runtime.configuration_revision_id,
            self.revision.pk,
        )
        self.assertIsInstance(execution.assistant, CalendarAssistantService)
        self.assertIs(execution.completion_hook, create_calendar_proposal)
        create_client.assert_called_once_with(self.revision)

    def test_invalid_model_json_fails_exchange_without_proposal(self):
        generator = Mock()
        generator.generate.return_value = "not-json"
        assistant = CalendarAssistantService(self.revision, generator)

        with self.assertRaises(LanguageModelResponseError):
            send_message(
                self.conversation,
                self.user,
                "Zakaži sastanak",
                self.functionality,
                self.runtime,
                assistant,
                create_calendar_proposal,
            )

        assistant_message = self.conversation.messages.get(role=Message.Role.ASSISTANT)
        self.assertEqual(assistant_message.status, Message.Status.FAILED)
        self.assertFalse(CalendarEventProposal.objects.exists())
