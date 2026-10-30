from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from knowledge.models import Document


class DocumentWorkflowTests(APITestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user(
            username="knowledge-admin",
            email="knowledge-admin@example.com",
            first_name="Knowledge",
            last_name="Admin",
            password="test-password",
            is_staff=True,
        )
        self.group = Group.objects.create(name="Engineering")
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def test_admin_creates_updates_lists_and_archives_document(self):
        created = self.client.post(
            reverse("document-list"),
            {
                "title": "Pravilnik",
                "description": "Interni dokument",
                "allowed_group_ids": [self.group.pk],
            },
            format="json",
        )
        document_id = created.data["id"]
        updated = self.client.patch(
            reverse("document-detail", args=[document_id]),
            {"title": "Novi pravilnik"},
            format="json",
        )
        listed = self.client.get(reverse("document-list"))
        archived = self.client.delete(reverse("document-detail", args=[document_id]))

        self.assertEqual(created.status_code, 201)
        self.assertEqual(updated.data["title"], "Novi pravilnik")
        self.assertEqual([item["id"] for item in listed.data], [document_id])
        self.assertEqual(archived.status_code, 204)
        self.assertFalse(Document.objects.get(pk=document_id).is_active)

    def test_document_membership_requires_current_version(self):
        document = Document.objects.create(title="Bez verzije", created_by=self.admin)

        response = self.client.post(
            reverse("document-membership-list"),
            {"document_ids": [document.pk], "functionality_code": "chat"},
            format="json",
        )

        self.assertEqual(response.status_code, 409)

    def test_non_admin_cannot_access_documents(self):
        user = get_user_model().objects.create_user(
            username="knowledge-user",
            password="test-password",
        )
        self.client.force_authenticate(user)

        self.assertEqual(self.client.get(reverse("document-list")).status_code, 403)
