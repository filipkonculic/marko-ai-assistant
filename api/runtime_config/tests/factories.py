from django.contrib.auth import get_user_model
from django.utils import timezone

from knowledge.models import KnowledgeBase, KnowledgeBaseIndex
from runtime_config.models import (
    ConfigurationProfile,
    ConfigurationRevision,
    EmbeddingModel,
    Functionality,
    KnowledgeBaseRevisionSettings,
    LLMEndpoint,
)


def create_user(*, suffix: str = "default"):
    return get_user_model().objects.create_user(
        username=f"user-{suffix}",
        email=f"user-{suffix}@example.com",
        first_name="Test",
        last_name="User",
        password="test-password",
    )


def create_configured_rag(*, suffix: str = "default", revision_status="draft"):
    user = create_user(suffix=suffix)
    functionality = Functionality.objects.create(
        code=f"functionality-{suffix}",
        name=f"Functionality {suffix}",
        uses_knowledge_base=True,
    )
    profile = ConfigurationProfile.objects.create(
        functionality=functionality,
        name=f"Profile {suffix}",
    )
    endpoint = LLMEndpoint.objects.create(
        name=f"Endpoint {suffix}",
        base_url="http://llm.example.test/v1",
    )
    embedding_model = EmbeddingModel.objects.create(
        model_id=f"embedding-{suffix}",
        display_name=f"Embedding {suffix}",
    )
    revision = ConfigurationRevision.objects.create(
        configuration=profile,
        version=1,
        status=revision_status,
        llm_endpoint=endpoint,
        llm_model_name="test-model",
        llm_temperature=0.2,
        llm_max_tokens=512,
        llm_timeout_seconds=30,
        created_by=user,
    )
    knowledge_base = KnowledgeBase.objects.create(functionality=functionality)
    KnowledgeBaseRevisionSettings.objects.create(
        revision=revision,
        system_prompt="Odgovori iz konteksta.",
        fallback_answer="Nemam odgovor.",
        embedding_model=embedding_model,
        chunk_size=500,
        vector_store_implementation="numpy",
        retrieval_top_k=5,
        min_relevance_score=0.2,
        use_reranking=False,
    )
    return SimpleRagFixture(
        user=user,
        functionality=functionality,
        profile=profile,
        revision=revision,
        knowledge_base=knowledge_base,
    )


class SimpleRagFixture:
    def __init__(self, *, user, functionality, profile, revision, knowledge_base):
        self.user = user
        self.functionality = functionality
        self.profile = profile
        self.revision = revision
        self.knowledge_base = knowledge_base

    def activate(self):
        self.revision.status = ConfigurationRevision.Status.READY
        self.revision.activated_at = timezone.now()
        self.revision.save(update_fields=["status", "activated_at"])
        self.profile.current_revision = self.revision
        self.profile.save(update_fields=["current_revision"])
        self.functionality.active_configuration = self.profile
        self.functionality.save(update_fields=["active_configuration"])
        return self

    def create_ready_index(self, *, revision=None, storage_identifier=None):
        index = KnowledgeBaseIndex.objects.create(
            knowledge_base=self.knowledge_base,
            configuration_revision=revision or self.revision,
            storage_identifier=(
                storage_identifier or f"test-index-{self.functionality.code}.npz"
            ),
            status=KnowledgeBaseIndex.Status.READY,
            completed_at=timezone.now(),
        )
        self.knowledge_base.active_index = index
        self.knowledge_base.save(update_fields=["active_index"])
        return index
