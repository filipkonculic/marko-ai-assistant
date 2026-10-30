from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from chat.models import Message, MessageFeedback
from chat.services import create_conversation
from runtime_config.tests.factories import create_configured_rag, create_user


class MessageFeedbackWorkflowTests(APITestCase):
    def test_user_can_set_change_and_remove_assistant_feedback(self):
        user = create_user(suffix="feedback-owner")
        fixture = create_configured_rag(suffix="feedback-workflow")
        conversation = create_conversation(user)
        Message.objects.create(
            conversation=conversation,
            functionality=fixture.functionality,
            author=user,
            role=Message.Role.USER,
            content="Pitanje",
            sequence_number=1,
            status=Message.Status.COMPLETED,
            completed_at=timezone.now(),
        )
        answer = Message.objects.create(
            conversation=conversation,
            functionality=fixture.functionality,
            configuration_revision=fixture.revision,
            role=Message.Role.ASSISTANT,
            sequence_number=2,
            status=Message.Status.COMPLETED,
            completed_at=timezone.now(),
        )
        self.client.force_authenticate(user)
        url = reverse("message-feedback-detail", args=[answer.pk])

        liked = self.client.put(url, {"rating": "like"}, format="json")
        disliked = self.client.put(url, {"rating": "dislike"}, format="json")
        removed = self.client.delete(url)

        self.assertEqual(liked.status_code, 200)
        self.assertEqual(disliked.data["rating"], "dislike")
        self.assertEqual(removed.status_code, 204)
        self.assertFalse(MessageFeedback.objects.filter(message=answer).exists())
