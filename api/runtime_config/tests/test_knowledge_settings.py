from django.db import IntegrityError, transaction
from django.test import TestCase

from runtime_config.models import (
    Functionality,
    KnowledgeBaseRevisionSettings,
)
from runtime_config.tests.factories import create_configured_rag


class KnowledgeSettingsModelTests(TestCase):
    def test_functionality_does_not_use_knowledge_base_by_default(self):
        functionality = Functionality.objects.create(
            code="calendar-test",
            name="Calendar test",
        )

        self.assertFalse(functionality.uses_knowledge_base)

    def test_rag_revision_has_typed_knowledge_settings(self):
        fixture = create_configured_rag(suffix="typed-settings")

        settings = fixture.revision.knowledge_settings

        self.assertTrue(fixture.functionality.uses_knowledge_base)
        self.assertEqual(settings.fallback_answer, "Nemam odgovor.")
        self.assertEqual(settings.embedding_model.model_id, "embedding-typed-settings")
        self.assertEqual(settings.chunk_size, 500)
        self.assertEqual(settings.vector_store_implementation, "numpy")

    def test_revision_accepts_only_one_knowledge_settings_row(self):
        fixture = create_configured_rag(suffix="one-to-one")

        with self.assertRaises(IntegrityError), transaction.atomic():
            KnowledgeBaseRevisionSettings.objects.create(
                revision=fixture.revision,
            )
