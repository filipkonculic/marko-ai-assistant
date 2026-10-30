from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from knowledge.models import Document


class DocumentVersionWorkflowTests(APITestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_user(
            username="version-admin",
            password="test-password",
            is_staff=True,
        )
        self.client.force_authenticate(self.admin)

    def test_uploads_version_and_rejects_duplicate_file(self):
        document = Document.objects.create(title="Verzije", created_by=self.admin)
        with TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            first = self.client.post(
                reverse("document-version-list", args=[document.pk]),
                {"file": SimpleUploadedFile("pravilnik.docx", b"Sadrzaj")},
                format="multipart",
            )
            duplicate = self.client.post(
                reverse("document-version-list", args=[document.pk]),
                {"file": SimpleUploadedFile("kopija.docx", b"Sadrzaj")},
                format="multipart",
            )

        self.assertEqual(first.status_code, 201)
        self.assertTrue(first.data["is_current"])
        self.assertEqual(first.data["version_number"], 1)
        self.assertEqual(duplicate.status_code, 409)

    def test_rejects_unsupported_document_format(self):
        document = Document.objects.create(title="Format", created_by=self.admin)

        response = self.client.post(
            reverse("document-version-list", args=[document.pk]),
            {"file": SimpleUploadedFile("program.exe", b"binary")},
            format="multipart",
        )

        self.assertEqual(response.status_code, 400)
