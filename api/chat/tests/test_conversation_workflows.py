from django.urls import reverse
from rest_framework.test import APITestCase

from runtime_config.tests.factories import create_user


class ConversationLifecycleWorkflowTests(APITestCase):
    def setUp(self):
        self.user = create_user(suffix="conversation-lifecycle")
        self.client.force_authenticate(self.user)

    def test_create_rename_list_and_archive_conversation(self):
        created = self.client.post(reverse("conversation-list"), format="json")
        conversation_id = created.data["id"]
        renamed = self.client.patch(
            reverse("conversation-detail", args=[conversation_id]),
            {"title": "Važan razgovor"},
            format="json",
        )
        listed = self.client.get(reverse("conversation-list"))
        archived = self.client.delete(
            reverse("conversation-detail", args=[conversation_id])
        )
        listed_after_archive = self.client.get(reverse("conversation-list"))

        self.assertEqual(created.status_code, 201)
        self.assertEqual(renamed.data["title"], "Važan razgovor")
        self.assertEqual([item["id"] for item in listed.data], [conversation_id])
        self.assertEqual(archived.status_code, 204)
        self.assertEqual(listed_after_archive.data, [])
