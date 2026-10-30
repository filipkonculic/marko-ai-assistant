from django.contrib.auth import get_user_model
from django.test import TestCase

from knowledge.models import KnowledgeBase
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    EmbeddingModel,
    Functionality,
    LLMEndpoint,
    RerankerModel,
)


class MigrationBaselineWorkflowTests(TestCase):
    def test_clean_database_contains_only_supported_system_seed_data(self):
        self.assertEqual(
            list(
                Functionality.objects.order_by("id").values_list(
                    "id", "code", "uses_knowledge_base"
                )
            ),
            [(1, "chat", True), (2, "calendar", False)],
        )
        self.assertEqual(
            list(
                KnowledgeBase.objects.values_list("functionality_id", "active_index_id")
            ),
            [(1, None)],
        )
        self.assertEqual(EmbeddingModel.objects.count(), 5)
        self.assertEqual(RerankerModel.objects.count(), 3)
        self.assertFalse(get_user_model().objects.exists())
        self.assertFalse(LLMEndpoint.objects.exists())
        self.assertFalse(ConfigurationProfile.objects.exists())
        self.assertFalse(ConfigurationRevision.objects.exists())
