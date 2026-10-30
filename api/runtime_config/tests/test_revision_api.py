from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    Functionality,
    LLMEndpoint,
)
from runtime_config.tests.factories import create_configured_rag, create_user


class RevisionApiRegressionTests(APITestCase):
    def setUp(self):
        self.fixture = create_configured_rag(suffix="revision-api")
        self.fixture.user.is_staff = True
        self.fixture.user.save(update_fields=["is_staff"])
        self.client = APIClient()
        self.client.force_authenticate(self.fixture.user)
        self.url = reverse(
            "revision-detail",
            kwargs={"revision_id": self.fixture.revision.pk},
        )

    def test_detail_returns_typed_knowledge_settings(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        settings = response.data["knowledge_settings"]
        self.assertEqual(settings["fallback_answer"], "Nemam odgovor.")
        self.assertEqual(
            settings["embedding_model"],
            self.fixture.revision.knowledge_settings.embedding_model_id,
        )
        self.assertEqual(settings["chunk_size"], 500)
        self.assertEqual(settings["vector_store_implementation"], "numpy")

    def test_functionality_response_exposes_knowledge_capability(self):
        response = self.client.get(reverse("functionality-list"))

        self.assertEqual(response.status_code, 200)
        functionality = next(
            item
            for item in response.data
            if item["code"] == self.fixture.functionality.code
        )
        self.assertTrue(functionality["uses_knowledge_base"])

    def test_patch_writes_flat_knowledge_fields_to_settings_model(self):
        response = self.client.patch(
            self.url,
            {
                "knowledge_settings": {
                    "system_prompt": "Novi sistemski prompt.",
                    "fallback_answer": "Novi fallback.",
                    "chunk_size": 750,
                },
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        settings = response.data["knowledge_settings"]
        self.assertEqual(settings["fallback_answer"], "Novi fallback.")
        self.assertEqual(settings["chunk_size"], 750)
        self.fixture.revision.refresh_from_db()
        self.fixture.revision.knowledge_settings.refresh_from_db()
        self.assertEqual(
            self.fixture.revision.knowledge_settings.system_prompt,
            "Novi sistemski prompt.",
        )
        self.assertEqual(
            self.fixture.revision.knowledge_settings.fallback_answer,
            "Novi fallback.",
        )
        self.assertEqual(self.fixture.revision.knowledge_settings.chunk_size, 750)


class NonKnowledgeRevisionApiTests(APITestCase):
    def setUp(self):
        self.user = create_user(suffix="non-knowledge-api-user")
        self.user.is_staff = True
        self.user.save(update_fields=["is_staff"])
        self.functionality = Functionality.objects.create(
            code="non-knowledge-api",
            name="Non-knowledge API",
            uses_knowledge_base=False,
        )
        profile = ConfigurationProfile.objects.create(
            functionality=self.functionality,
            name="Non-knowledge profile",
        )
        endpoint = LLMEndpoint.objects.create(
            name="Non-knowledge endpoint",
            base_url="http://llm.example.test/v1",
        )
        self.revision = ConfigurationRevision.objects.create(
            configuration=profile,
            version=1,
            status=ConfigurationRevision.Status.READY,
            llm_endpoint=endpoint,
            llm_model_name="test-model",
            created_by=self.user,
        )
        profile.current_revision = self.revision
        profile.save(update_fields=["current_revision"])
        self.functionality.active_configuration = profile
        self.functionality.save(update_fields=["active_configuration"])
        self.client.force_authenticate(self.user)

    def test_common_settings_can_be_updated_without_knowledge_payload(self):
        self.revision.status = ConfigurationRevision.Status.DRAFT
        self.revision.save(update_fields=["status"])

        response = self.client.patch(
            reverse("revision-detail", args=[self.revision.pk]),
            {"llm_model_name": "novi-model"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data["knowledge_settings"])
        self.assertEqual(response.data["llm_model_name"], "novi-model")

    def test_knowledge_payload_is_rejected_for_non_knowledge_functionality(self):
        self.revision.status = ConfigurationRevision.Status.DRAFT
        self.revision.save(update_fields=["status"])

        response = self.client.patch(
            reverse("revision-detail", args=[self.revision.pk]),
            {"knowledge_settings": {}},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("knowledge_settings", response.data)

    def test_ready_non_knowledge_functionality_is_available(self):
        response = self.client.get(reverse("functionality-list"))

        functionality = next(
            item for item in response.data if item["code"] == self.functionality.code
        )
        self.assertEqual(functionality["availability"], "available")
        self.assertEqual(functionality["rebuild_status"], "idle")
