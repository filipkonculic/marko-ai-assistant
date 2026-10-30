from functools import lru_cache

from assistant.llm import OpenAICompatibleClient
from assistant.services.answering import AssistantService
from knowledge.models import KnowledgeBaseIndex
from knowledge.services.indexing import create_embedding_model
from rag.reranking import CrossEncoderReranker
from rag.retrieval import RetrievalService
from runtime_config.models import ConfigurationRevision
from runtime_config.services import (
    FunctionalityRuntime,
    build_assistant_configuration,
    configuration_revision_cache_token,
)
from runtime_config.services.api_keys import decrypt_api_key
from vector.configuration import VectorStoreConfiguration
from vector.factory import create_vector_store


def create_language_model_client(
    revision: ConfigurationRevision,
) -> OpenAICompatibleClient:
    return OpenAICompatibleClient(
        url=f"{revision.llm_endpoint.base_url.rstrip('/')}/chat/completions",
        api_key=decrypt_api_key(revision.llm_endpoint.encrypted_api_key),
        model_name=revision.llm_model_name,
        temperature=revision.llm_temperature,
        max_tokens=revision.llm_max_tokens,
        timeout_seconds=revision.llm_timeout_seconds,
    )


@lru_cache(maxsize=8)
def _build_assistant_service(
    functionality_id: int,
    configuration_revision_id: int,
    knowledge_base_index_id: int,
    configuration_cache_token: str,
    vector_store_configuration: VectorStoreConfiguration,
) -> AssistantService:
    revision = ConfigurationRevision.objects.select_related(
        "knowledge_settings__embedding_model",
        "knowledge_settings__reranker_model",
        "llm_endpoint",
    ).get(pk=configuration_revision_id)
    index = KnowledgeBaseIndex.objects.get(
        pk=knowledge_base_index_id,
        knowledge_base__functionality_id=functionality_id,
    )
    if configuration_revision_cache_token(revision) != configuration_cache_token:
        raise RuntimeError(
            "Aktivna konfiguracija se promijenila tokom pripreme servisa."
        )
    configuration = build_assistant_configuration(revision)
    retrieval = RetrievalService(
        create_embedding_model(configuration.embedding_model_name),
        create_vector_store(vector_store_configuration),
        index.pk,
    )
    reranker = (
        CrossEncoderReranker(configuration.reranker_model_name)
        if configuration.use_reranking
        else None
    )
    language_model = create_language_model_client(revision)
    return AssistantService(configuration, retrieval, language_model, reranker)


def get_assistant_service(runtime: FunctionalityRuntime) -> AssistantService:
    return _build_assistant_service(
        runtime.functionality_id,
        runtime.configuration_revision_id,
        runtime.knowledge_base_index_id,
        runtime.configuration_cache_token,
        runtime.vector_store_configuration,
    )
