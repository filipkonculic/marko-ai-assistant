from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from chat.models import Message, MessageFeedback
from chat.services import create_conversation
from runtime_config.tests.factories import create_configured_rag


class FeedbackDetailApiTests(APITestCase):
    def test_exposes_knowledge_base_capability_for_functionality(self):
        fixture = create_configured_rag(suffix="feedback-capability").activate()
        fixture.functionality.uses_knowledge_base = False
        fixture.functionality.save(update_fields=["uses_knowledge_base"])
        fixture.user.is_staff = True
        fixture.user.save(update_fields=["is_staff"])
        conversation = create_conversation(fixture.user)
        Message.objects.create(
            conversation=conversation,
            functionality=fixture.functionality,
            author=fixture.user,
            role=Message.Role.USER,
            content="Kreiraj sastanak sutra u 10.",
            sequence_number=1,
            status=Message.Status.COMPLETED,
            completed_at=timezone.now(),
        )
        answer = Message.objects.create(
            conversation=conversation,
            functionality=fixture.functionality,
            configuration_revision=fixture.revision,
            role=Message.Role.ASSISTANT,
            content="Prijedlog događaja",
            sequence_number=2,
            status=Message.Status.COMPLETED,
            completed_at=timezone.now(),
        )
        feedback = MessageFeedback.objects.create(
            message=answer,
            user=fixture.user,
            rating=MessageFeedback.Rating.LIKE,
        )
        client = APIClient()
        client.force_authenticate(fixture.user)

        response = client.get(
            reverse("feedback-detail", kwargs={"feedback_id": feedback.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["functionality"],
            {
                "name": fixture.functionality.name,
                "uses_knowledge_base": False,
            },
        )
