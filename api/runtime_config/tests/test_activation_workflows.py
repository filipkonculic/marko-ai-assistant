from unittest.mock import patch

from django.test import TestCase

from knowledge.models import KnowledgeBaseIndex
from runtime_config.exceptions import RevisionActivationFailedError
from runtime_config.models import ConfigurationRevision
from runtime_config.services.activation import activate_revision
from runtime_config.services.revisions import create_draft_revision
from runtime_config.tests.factories import create_configured_rag


class ConfigurationActivationWorkflowTests(TestCase):
    def test_activates_non_knowledge_functionality_without_index(self):
        fixture = create_configured_rag(suffix="non-knowledge")
        fixture.revision.knowledge_settings.delete()
        fixture.knowledge_base.delete()
        fixture.functionality.uses_knowledge_base = False
        fixture.functionality.save(update_fields=["uses_knowledge_base"])

        result = activate_revision(fixture.revision.pk, fixture.user)

        fixture.revision.refresh_from_db()
        fixture.profile.refresh_from_db()
        fixture.functionality.refresh_from_db()
        self.assertFalse(result.reindexed)
        self.assertIsNone(result.active_index_id)
        self.assertEqual(fixture.revision.status, ConfigurationRevision.Status.READY)
        self.assertEqual(fixture.profile.current_revision_id, fixture.revision.pk)
        self.assertEqual(
            fixture.functionality.active_configuration_id,
            fixture.profile.pk,
        )

    def test_activates_non_index_change_without_rebuilding_index(self):
        fixture = create_configured_rag(suffix="activate").activate()
        active_index = fixture.create_ready_index()
        draft = create_draft_revision(fixture.profile, fixture.user)
        draft.knowledge_settings.system_prompt = "Izmijenjeni sistemski prompt."
        draft.knowledge_settings.save(update_fields=["system_prompt"])

        with patch(
            "runtime_config.services.activation._build_candidate"
        ) as build_candidate:
            result = activate_revision(draft.pk, fixture.user)

        build_candidate.assert_not_called()
        self.assertFalse(result.reindexed)
        self.assertEqual(result.active_index_id, active_index.pk)
        draft.refresh_from_db()
        fixture.revision.refresh_from_db()
        fixture.profile.refresh_from_db()
        self.assertEqual(draft.status, ConfigurationRevision.Status.READY)
        self.assertEqual(
            fixture.revision.status,
            ConfigurationRevision.Status.ARCHIVED,
        )
        self.assertEqual(fixture.profile.current_revision_id, draft.pk)

    def test_failed_index_build_keeps_previous_configuration_active(self):
        fixture = create_configured_rag(suffix="activation-failure").activate()
        active_index = fixture.create_ready_index()
        draft = create_draft_revision(fixture.profile, fixture.user)
        draft.knowledge_settings.chunk_size += 1
        draft.knowledge_settings.save(update_fields=["chunk_size"])

        with patch(
            "runtime_config.services.activation._build_candidate",
            side_effect=RuntimeError("index build failed"),
        ):
            with self.assertRaises(RevisionActivationFailedError):
                activate_revision(draft.pk, fixture.user)

        draft.refresh_from_db()
        fixture.profile.refresh_from_db()
        fixture.knowledge_base.refresh_from_db()
        failed_index = KnowledgeBaseIndex.objects.exclude(pk=active_index.pk).get()
        self.assertEqual(draft.status, ConfigurationRevision.Status.FAILED)
        self.assertEqual(draft.activation_error, "index build failed")
        self.assertEqual(fixture.profile.current_revision_id, fixture.revision.pk)
        self.assertEqual(fixture.knowledge_base.active_index_id, active_index.pk)
        self.assertEqual(failed_index.status, KnowledgeBaseIndex.Status.FAILED)
        self.assertEqual(failed_index.error_message, "index build failed")
