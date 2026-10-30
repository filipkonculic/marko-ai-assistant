from django.core.exceptions import ValidationError
from django.test import TestCase

from runtime_config.models import ConfigurationRevision, Functionality
from runtime_config.services.profiles import create_configuration_profile
from runtime_config.services.revision_impact import calculate_revision_impact
from runtime_config.services.revision_validation import validate_revision
from runtime_config.services.revisions import create_draft_revision
from runtime_config.tests.factories import create_configured_rag, create_user


class RevisionRegressionTests(TestCase):
    def test_profile_creation_also_creates_first_empty_draft(self):
        user = create_user(suffix="profile")
        functionality = Functionality.objects.create(
            code="profile-test",
            name="Profile test",
        )

        profile = create_configuration_profile(
            functionality,
            name="Primary",
            user=user,
        )

        revision = profile.revisions.get()
        self.assertEqual(revision.version, 1)
        self.assertEqual(revision.status, ConfigurationRevision.Status.DRAFT)
        self.assertEqual(revision.created_by, user)

    def test_knowledge_profile_creation_adds_empty_typed_settings(self):
        user = create_user(suffix="knowledge-profile")
        functionality = Functionality.objects.create(
            code="knowledge-profile-test",
            name="Knowledge profile test",
            uses_knowledge_base=True,
        )

        profile = create_configuration_profile(
            functionality,
            name="Primary",
            user=user,
        )

        settings = profile.revisions.get().knowledge_settings
        self.assertEqual(settings.fallback_answer, "")
        self.assertIsNone(settings.embedding_model)
        self.assertIsNone(settings.chunk_size)

    def test_new_draft_copies_all_editable_values_from_current_revision(self):
        fixture = create_configured_rag(suffix="copy").activate()

        draft = create_draft_revision(fixture.profile, fixture.user)

        self.assertEqual(draft.version, 2)
        self.assertEqual(draft.based_on, fixture.revision)
        self.assertEqual(
            draft.knowledge_settings.system_prompt,
            fixture.revision.knowledge_settings.system_prompt,
        )
        self.assertEqual(
            draft.knowledge_settings.fallback_answer,
            fixture.revision.knowledge_settings.fallback_answer,
        )
        self.assertEqual(draft.llm_endpoint, fixture.revision.llm_endpoint)
        self.assertEqual(
            draft.knowledge_settings.embedding_model,
            fixture.revision.knowledge_settings.embedding_model,
        )
        self.assertEqual(
            draft.knowledge_settings.chunk_size,
            fixture.revision.knowledge_settings.chunk_size,
        )
        self.assertEqual(
            draft.knowledge_settings.vector_store_implementation,
            fixture.revision.knowledge_settings.vector_store_implementation,
        )

    def test_complete_validation_reports_required_rag_fields(self):
        fixture = create_configured_rag(suffix="validation")
        settings = fixture.revision.knowledge_settings
        settings.fallback_answer = ""
        settings.embedding_model = None
        settings.retrieval_top_k = None
        settings.vector_store_implementation = ""

        with self.assertRaises(ValidationError) as raised:
            validate_revision(fixture.revision)

        errors = raised.exception.message_dict
        self.assertIn("fallback_answer", errors)
        self.assertIn("embedding_model", errors)
        self.assertIn("retrieval_top_k", errors)
        self.assertIn("vector_store_implementation", errors)

    def test_non_index_change_does_not_require_reindex_with_active_index(self):
        fixture = create_configured_rag(suffix="impact").activate()
        fixture.create_ready_index()
        draft = create_draft_revision(fixture.profile, fixture.user)
        draft.knowledge_settings.system_prompt = "Novi sistemski prompt."
        draft.knowledge_settings.save(update_fields=["system_prompt"])

        impact = calculate_revision_impact(draft)

        self.assertIn("system_prompt", impact.changed_fields)
        self.assertEqual(impact.index_relevant_changes, ())
        self.assertFalse(impact.requires_reindex)

    def test_embedding_change_requires_reindex(self):
        fixture = create_configured_rag(suffix="reindex").activate()
        fixture.create_ready_index()
        draft = create_draft_revision(fixture.profile, fixture.user)
        draft.knowledge_settings.chunk_size += 1
        draft.knowledge_settings.save(update_fields=["chunk_size"])

        impact = calculate_revision_impact(draft)

        self.assertEqual(impact.index_relevant_changes, ("chunk_size",))
        self.assertTrue(impact.requires_reindex)
