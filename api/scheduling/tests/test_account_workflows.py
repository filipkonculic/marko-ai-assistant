from unittest.mock import patch

from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from common.encryption import decrypt_secret, encrypt_secret
from runtime_config.tests.factories import create_user
from scheduling.integrations import CalendarCandidate
from scheduling.models import NextcloudCalendarAccount


@override_settings(NEXTCLOUD_BASE_URL="https://nextcloud.example.test")
class CalendarAccountWorkflowTests(APITestCase):
    def setUp(self):
        self.admin = create_user(suffix="calendar-admin")
        self.admin.is_staff = True
        self.admin.save(update_fields=["is_staff"])
        self.user = create_user(suffix="calendar-owner")
        self.client = APIClient()
        self.client.force_authenticate(self.admin)
        self.url = reverse(
            "admin-user-calendar-account",
            kwargs={"user_id": self.user.pk},
        )

    def test_get_returns_null_when_account_is_not_configured(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json())
        self.assertEqual(response["Content-Type"], "application/json")

    def test_put_encrypts_password_and_never_returns_it(self):
        response = self.client.put(
            self.url,
            {
                "username": "nextcloud-user",
                "app_password": "secret-app-password",
                "calendar_url": "https://nextcloud.example.test/calendars/user/personal/",
                "calendar_display_name": "Personal",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertNotIn("app_password", response.data)
        self.assertTrue(response.data["has_app_password"])
        account = NextcloudCalendarAccount.objects.get(user=self.user)
        self.assertNotEqual(account.encrypted_app_password, "secret-app-password")
        self.assertEqual(
            decrypt_secret(account.encrypted_app_password),
            "secret-app-password",
        )

    def test_create_requires_password_and_selected_calendar(self):
        response = self.client.put(
            self.url,
            {"username": "nextcloud-user"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("app_password", response.data)
        self.assertIn("calendar_url", response.data)
        self.assertIn("calendar_display_name", response.data)

    def test_selected_calendar_must_belong_to_configured_server(self):
        response = self.client.put(
            self.url,
            {
                "username": "nextcloud-user",
                "app_password": "secret-app-password",
                "calendar_url": "https://other.example.test/calendars/personal/",
                "calendar_display_name": "Personal",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("calendar_url", response.data)

    def test_update_without_password_preserves_existing_secret(self):
        account = NextcloudCalendarAccount.objects.create(
            user=self.user,
            username="nextcloud-user",
            encrypted_app_password="encrypted-value",
        )

        response = self.client.put(
            self.url,
            {"calendar_display_name": "Team"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        account.refresh_from_db()
        self.assertEqual(account.encrypted_app_password, "encrypted-value")
        self.assertEqual(account.calendar_display_name, "Team")

    def test_update_rejects_blank_password_instead_of_erasing_secret(self):
        account = NextcloudCalendarAccount.objects.create(
            user=self.user,
            username="nextcloud-user",
            encrypted_app_password=encrypt_secret("app-password"),
        )

        response = self.client.put(
            self.url,
            {"app_password": ""},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        account.refresh_from_db()
        self.assertEqual(decrypt_secret(account.encrypted_app_password), "app-password")

    def test_non_admin_cannot_access_account(self):
        self.client.force_authenticate(self.user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 403)

    def test_archived_user_account_can_be_read_but_not_changed_or_checked(self):
        NextcloudCalendarAccount.objects.create(
            user=self.user,
            username="archived-nextcloud-user",
            encrypted_app_password=encrypt_secret("app-password"),
        )
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(
            self.client.put(
                self.url,
                {"username": "changed"},
                format="json",
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                f"{self.url}check/",
                {"username": "archived-nextcloud-user"},
                format="json",
            ).status_code,
            404,
        )

    @patch("scheduling.services.accounts.discover_calendars")
    def test_check_supports_unsaved_account_credentials(self, discover):
        discover.return_value = ()

        response = self.client.post(
            f"{self.url}check/",
            {"username": "new-user", "app_password": "new-password"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"calendars": []})
        discover.assert_called_once()

    @patch("scheduling.services.accounts.discover_calendars")
    def test_check_returns_writable_calendars(self, discover):
        NextcloudCalendarAccount.objects.create(
            user=self.user,
            username="nextcloud-user",
            encrypted_app_password=encrypt_secret("app-password"),
        )
        discover.return_value = (
            CalendarCandidate(
                url="http://nextcloud/calendars/user/personal/",
                display_name="Personal",
            ),
        )

        response = self.client.post(
            f"{self.url}check/",
            {"username": "nextcloud-user", "app_password": ""},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["calendars"][0]["display_name"], "Personal")
        discover.assert_called_once()
