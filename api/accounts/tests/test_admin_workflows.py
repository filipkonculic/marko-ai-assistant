from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase


class AdminAccountWorkflowTests(APITestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user(
            username="admin",
            email="admin@example.com",
            first_name="Admin",
            last_name="User",
            password="Strong-password-123",
            is_staff=True,
        )
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def test_admin_creates_updates_and_archives_user(self):
        group = Group.objects.create(name="Employees")
        created = self.client.post(
            reverse("accounts:admin-user-list"),
            {
                "username": "employee",
                "email": "employee@example.com",
                "first_name": "Test",
                "last_name": "Employee",
                "password": "Strong-password-456",
                "group_ids": [group.pk],
            },
            format="json",
        )

        self.assertEqual(created.status_code, 201)
        user = get_user_model().objects.get(username="employee")
        self.assertTrue(user.check_password("Strong-password-456"))
        self.assertEqual(
            list(user.groups.values_list("name", flat=True)), ["Employees"]
        )

        updated = self.client.patch(
            reverse("accounts:admin-user-detail", args=[user.pk]),
            {"first_name": "Updated"},
            format="json",
        )
        archived = self.client.delete(
            reverse("accounts:admin-user-detail", args=[user.pk])
        )

        self.assertEqual(updated.status_code, 200)
        self.assertEqual(archived.status_code, 204)
        user.refresh_from_db()
        self.assertEqual(user.first_name, "Updated")
        self.assertFalse(user.is_active)

    def test_non_admin_cannot_manage_users(self):
        user = get_user_model().objects.create_user(
            username="member",
            email="member@example.com",
            first_name="Regular",
            last_name="User",
            password="Strong-password-789",
        )
        self.client.force_authenticate(user)

        response = self.client.get(reverse("accounts:admin-user-list"))

        self.assertEqual(response.status_code, 403)
