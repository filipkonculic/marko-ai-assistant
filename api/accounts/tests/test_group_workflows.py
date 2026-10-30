from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework.test import APITestCase


class GroupManagementWorkflowTests(APITestCase):
    def test_admin_manages_group_lifecycle(self):
        admin = get_user_model().objects.create_user(
            username="group-admin",
            password="test-password",
            is_staff=True,
        )
        self.client.force_authenticate(admin)

        created = self.client.post(
            reverse("accounts:admin-group-list"),
            {"name": "Operations"},
            format="json",
        )
        group_id = created.data["id"]
        updated = self.client.patch(
            reverse("accounts:admin-group-detail", args=[group_id]),
            {"name": "Support"},
            format="json",
        )
        deleted = self.client.delete(
            reverse("accounts:admin-group-detail", args=[group_id])
        )

        self.assertEqual(created.status_code, 201)
        self.assertEqual(updated.data["name"], "Support")
        self.assertEqual(deleted.status_code, 204)
        self.assertFalse(Group.objects.filter(pk=group_id).exists())
