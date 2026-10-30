from django.test import TestCase

from runtime_config.exceptions import (
    FunctionalityNotConfiguredError,
    FunctionalityUnavailableError,
)
from runtime_config.models import ConfigurationRevision
from runtime_config.services.revisions import create_draft_revision
from runtime_config.services.runtime import get_functionality_runtime
from runtime_config.tests.factories import create_configured_rag


class RuntimeRegressionTests(TestCase):
    def test_runtime_contains_active_revision_and_index_configuration(self):
        fixture = create_configured_rag(suffix="runtime").activate()
        index = fixture.create_ready_index()

        runtime = get_functionality_runtime(fixture.functionality.code)

        self.assertEqual(runtime.functionality_id, fixture.functionality.pk)
        self.assertEqual(runtime.configuration_revision_id, fixture.revision.pk)
        self.assertEqual(runtime.knowledge_base_id, fixture.knowledge_base.pk)
        self.assertEqual(runtime.knowledge_base_index_id, index.pk)
        self.assertEqual(
            runtime.assistant_configuration.fallback_answer,
            fixture.revision.knowledge_settings.fallback_answer,
        )
        self.assertEqual(runtime.vector_store_configuration.implementation, "numpy")
        self.assertEqual(
            runtime.vector_store_configuration.storage_identifier,
            index.storage_identifier,
        )

    def test_runtime_rejects_functionality_without_active_revision(self):
        fixture = create_configured_rag(suffix="inactive")

        with self.assertRaises(FunctionalityNotConfiguredError):
            get_functionality_runtime(fixture.functionality.code)

    def test_runtime_rejects_missing_active_index(self):
        fixture = create_configured_rag(suffix="missing-index").activate()

        with self.assertRaises(FunctionalityUnavailableError):
            get_functionality_runtime(fixture.functionality.code)

    def test_runtime_rejects_inactive_active_profile(self):
        fixture = create_configured_rag(suffix="inactive-profile").activate()
        fixture.create_ready_index()
        fixture.profile.is_active = False
        fixture.profile.save(update_fields=["is_active"])

        with self.assertRaises(FunctionalityNotConfiguredError):
            get_functionality_runtime(fixture.functionality.code)

    def test_runtime_rejects_index_incompatible_with_active_revision(self):
        fixture = create_configured_rag(suffix="incompatible").activate()
        incompatible_revision = create_draft_revision(fixture.profile, fixture.user)
        incompatible_revision.status = ConfigurationRevision.Status.ARCHIVED
        incompatible_revision.save(update_fields=["status"])
        incompatible_revision.knowledge_settings.chunk_size = (
            fixture.revision.knowledge_settings.chunk_size + 1
        )
        incompatible_revision.knowledge_settings.save(update_fields=["chunk_size"])
        fixture.create_ready_index(revision=incompatible_revision)

        with self.assertRaises(FunctionalityNotConfiguredError):
            get_functionality_runtime(fixture.functionality.code)
