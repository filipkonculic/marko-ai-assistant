from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase


class AuthenticatedSessionWorkflowTests(APITestCase):
    def test_authenticated_user_reads_profile_and_logs_out(self):
        user = get_user_model().objects.create_user(
            username="session-user",
            password="test-password",
        )
        self.client.force_authenticate(user)

        profile = self.client.get(reverse("accounts:me"))
        logout = self.client.post(reverse("accounts:logout"))

        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["username"], user.username)
        self.assertEqual(logout.status_code, 204)
