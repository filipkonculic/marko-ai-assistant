from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from assistant.services.answering import AnswerResult
from chat.models import Message
from chat.services import create_conversation, send_message
from runtime_config.exceptions import FunctionalityNotConfiguredError
from runtime_config.tests.factories import create_configured_rag, create_user


class ConversationMessageWorkflowTests(APITestCase):
    def setUp(self):
        self.fixture = create_configured_rag(suffix="chat-api").activate()
        self.index = self.fixture.create_ready_index()
        self.conversation = create_conversation(self.fixture.user)
        self.client = APIClient()
        self.client.force_authenticate(self.fixture.user)
        self.url = reverse(
            "conversation-message-list",
            kwargs={"conversation_id": self.conversation.pk},
        )

    @patch("chat.views.build_message_execution")
    def test_send_message_returns_completed_exchange(
        self,
        build_execution,
    ):
        assistant = Mock()
        assistant.answer.return_value = AnswerResult("Testni odgovor", [])
        build_execution.return_value = SimpleNamespace(
            runtime=self._runtime(),
            assistant=assistant,
            completion_hook=None,
        )

        response = self.client.post(
            self.url,
            {
                "content": "Moje pitanje",
                "functionality_code": self.fixture.functionality.code,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["user_message"]["sequence_number"], 1)
        self.assertEqual(response.data["assistant_message"]["sequence_number"], 2)
        self.assertEqual(
            response.data["assistant_message"]["content"], "Testni odgovor"
        )
        self.assertEqual(
            response.data["assistant_message"]["status"],
            Message.Status.COMPLETED,
        )
        self.assertEqual(self.conversation.messages.count(), 2)

    @patch("chat.views.build_message_execution")
    def test_missing_runtime_returns_503_without_creating_messages(
        self, build_execution
    ):
        build_execution.side_effect = FunctionalityNotConfiguredError("Nema revizije.")

        response = self.client.post(
            self.url,
            {
                "content": "Moje pitanje",
                "functionality_code": self.fixture.functionality.code,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data, {"detail": "Nema revizije."})
        self.assertFalse(self.conversation.messages.exists())

    def test_non_participant_cannot_send_message(self):
        outsider = create_user(suffix="outsider")
        self.client.force_authenticate(outsider)

        response = self.client.post(
            self.url,
            {
                "content": "Tuđe pitanje",
                "functionality_code": self.fixture.functionality.code,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(self.conversation.messages.exists())

    def _runtime(self):
        return SimpleNamespace(
            configuration_revision_id=self.fixture.revision.pk,
            knowledge_base_index_id=self.index.pk,
        )


class FailedMessageWorkflowTests(APITestCase):
    def test_assistant_failure_marks_pending_message_as_failed(self):
        fixture = create_configured_rag(suffix="chat-failure").activate()
        index = fixture.create_ready_index()
        conversation = create_conversation(fixture.user)
        assistant = Mock()
        assistant.answer.side_effect = RuntimeError("LLM failed")
        runtime = SimpleNamespace(
            configuration_revision_id=fixture.revision.pk,
            knowledge_base_index_id=index.pk,
        )

        with self.assertRaises(RuntimeError):
            send_message(
                conversation,
                fixture.user,
                "Pitanje",
                fixture.functionality,
                runtime,
                assistant,
            )

        messages = list(conversation.messages.order_by("sequence_number"))
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0].status, Message.Status.COMPLETED)
        self.assertEqual(messages[1].status, Message.Status.FAILED)
        self.assertEqual(messages[1].error_code, "RuntimeError")
