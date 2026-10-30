from dataclasses import dataclass

from config.assistant_configuration import AssistantConfiguration
from knowledge.models import KnowledgeBase, KnowledgeBaseIndex
from runtime_config.exceptions import (
    FunctionalityNotConfiguredError,
    FunctionalityUnavailableError,
)
from runtime_config.models import ConfigurationRevision, Functionality
from runtime_config.services.api_keys import decrypt_api_key
from runtime_config.services.rag_state import is_knowledge_base_available
from vector.configuration import VectorStoreConfiguration


@dataclass(frozen=True)
class FunctionalityRuntime:
    functionality_id: int
    configuration_revision_id: int
    knowledge_base_id: int
    knowledge_base_index_id: int
    configuration_cache_token: str
    assistant_configuration: AssistantConfiguration
    vector_store_configuration: VectorStoreConfiguration


def build_assistant_configuration(
    revision: ConfigurationRevision,
) -> AssistantConfiguration:
    settings = revision.knowledge_settings
    return AssistantConfiguration(
        fallback_answer=settings.fallback_answer,
        system_prompt=settings.system_prompt,
        retrieval_index=settings.vector_store_implementation,
        chunk_size=settings.chunk_size,
        embedding_model_name=settings.embedding_model.model_id,
        retrieval_top_k=settings.retrieval_top_k,
        min_relevance_score=settings.min_relevance_score,
        use_reranking=settings.use_reranking,
        reranker_model_name=(
            settings.reranker_model.model_id
            if settings.reranker_model is not None
            else ""
        ),
        rerank_top_k=settings.rerank_top_k,
        min_rerank_score=settings.min_rerank_score,
        use_rerank_score_margin=settings.use_rerank_score_margin,
        rerank_score_margin=settings.rerank_score_margin,
        openai_compatible_url=(
            f"{revision.llm_endpoint.base_url.rstrip('/')}/chat/completions"
        ),
        llm_api_key=decrypt_api_key(revision.llm_endpoint.encrypted_api_key),
        llm_model_name=revision.llm_model_name,
        llm_temperature=revision.llm_temperature,
        llm_max_tokens=revision.llm_max_tokens,
        llm_timeout_seconds=revision.llm_timeout_seconds,
    )


def configuration_revision_cache_token(revision: ConfigurationRevision) -> str:
    settings = revision.knowledge_settings
    values = (
        revision.pk,
        settings.system_prompt,
        settings.fallback_answer,
        revision.llm_endpoint.updated_at.isoformat(),
        revision.llm_model_name,
        revision.llm_temperature,
        revision.llm_max_tokens,
        revision.llm_timeout_seconds,
        settings.retrieval_top_k,
        settings.min_relevance_score,
        settings.use_reranking,
        settings.reranker_model.model_id if settings.reranker_model else "",
        settings.rerank_top_k,
        settings.min_rerank_score,
        settings.use_rerank_score_margin,
        settings.rerank_score_margin,
        settings.embedding_model.model_id,
        settings.chunk_size,
        settings.vector_store_implementation,
    )
    return repr(values)


def _index_is_compatible(
    index_revision: ConfigurationRevision,
    active_revision: ConfigurationRevision,
) -> bool:
    index_settings = index_revision.knowledge_settings
    active_settings = active_revision.knowledge_settings
    return (
        index_settings.embedding_model_id == active_settings.embedding_model_id
        and index_settings.chunk_size == active_settings.chunk_size
        and index_settings.vector_store_implementation
        == active_settings.vector_store_implementation
    )


def _load_functionality(code: str) -> Functionality:
    try:
        return Functionality.objects.select_related(
            "active_configuration__current_revision__knowledge_settings__embedding_model",
            "active_configuration__current_revision__knowledge_settings__reranker_model",
            "active_configuration__current_revision__llm_endpoint",
            "knowledge_base__active_index__configuration_revision__knowledge_settings__embedding_model",
            "knowledge_base__active_index__configuration_revision__"
            "configuration__functionality",
        ).get(code=code, is_active=True)
    except Functionality.DoesNotExist as error:
        raise FunctionalityNotConfiguredError(
            f"Aktivna funkcionalnost {code!r} nije konfigurirana."
        ) from error


def _get_knowledge_base(functionality: Functionality, code: str) -> KnowledgeBase:
    try:
        return functionality.knowledge_base
    except Functionality.knowledge_base.RelatedObjectDoesNotExist as error:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {code!r} nema bazu znanja."
        ) from error


def get_active_configuration_revision(
    functionality: Functionality,
) -> ConfigurationRevision:
    code = functionality.code
    configuration = functionality.active_configuration
    revision = configuration.current_revision if configuration else None
    if revision is None:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {code!r} nema aktivnu konfiguracijsku reviziju."
        )
    if not configuration.is_active:
        raise FunctionalityNotConfiguredError(
            f"Aktivna konfiguracija funkcionalnosti {code!r} nije dostupna."
        )
    revision = ConfigurationRevision.objects.select_related("llm_endpoint").get(
        pk=revision.pk
    )
    if configuration.functionality_id != functionality.pk:
        raise FunctionalityNotConfiguredError(
            f"Aktivna konfiguracija funkcionalnosti {code!r} pripada drugoj funkcionalnosti."
        )
    if revision.configuration_id != configuration.pk:
        raise FunctionalityNotConfiguredError(
            f"Trenutna revizija funkcionalnosti {code!r} pripada drugom profilu."
        )
    if revision.status != ConfigurationRevision.Status.READY:
        raise FunctionalityUnavailableError(
            f"Konfiguracija funkcionalnosti {code!r} nije spremna."
        )
    if revision.llm_endpoint is None or not revision.llm_endpoint.is_active:
        raise FunctionalityUnavailableError(
            f"Funkcionalnost {code!r} nema dostupan LLM endpoint."
        )
    return revision


def _validate_knowledge_settings(
    functionality: Functionality,
    revision: ConfigurationRevision,
    code: str,
) -> None:
    settings = getattr(revision, "knowledge_settings", None)
    if settings is None:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {code!r} nema postavke baze znanja."
        )
    if settings.use_reranking and settings.reranker_model is None:
        raise FunctionalityUnavailableError(
            f"Model za ponovno rangiranje funkcionalnosti {code!r} nije dostupan."
        )


def _validate_active_index(
    functionality: Functionality,
    knowledge_base: KnowledgeBase,
    index: KnowledgeBaseIndex,
    revision: ConfigurationRevision,
    code: str,
) -> None:
    if not is_knowledge_base_available(knowledge_base):
        raise FunctionalityUnavailableError(
            f"Baza znanja funkcionalnosti {code!r} nije spremna."
        )
    if index.knowledge_base_id != knowledge_base.pk:
        raise FunctionalityNotConfiguredError(
            f"Aktivni indeks funkcionalnosti {code!r} pripada drugoj bazi znanja."
        )
    if index.configuration_revision.configuration.functionality_id != functionality.pk:
        raise FunctionalityNotConfiguredError(
            f"Aktivni indeks funkcionalnosti {code!r} koristi reviziju druge "
            "funkcionalnosti."
        )
    if not _index_is_compatible(index.configuration_revision, revision):
        raise FunctionalityNotConfiguredError(
            f"Aktivni indeks funkcionalnosti {code!r} nije kompatibilan s njenom "
            "konfiguracijom."
        )


def get_functionality_runtime(code: str) -> FunctionalityRuntime:
    functionality = _load_functionality(code)
    if not functionality.uses_knowledge_base:
        raise FunctionalityNotConfiguredError(
            f"Funkcionalnost {code!r} ne koristi bazu znanja."
        )
    revision = get_active_configuration_revision(functionality)

    knowledge_base = _get_knowledge_base(functionality, code)
    index = knowledge_base.active_index
    _validate_knowledge_settings(functionality, revision, code)
    if index is None:
        raise FunctionalityUnavailableError(
            f"Baza znanja funkcionalnosti {code!r} nije spremna."
        )
    _validate_active_index(functionality, knowledge_base, index, revision, code)

    return FunctionalityRuntime(
        functionality_id=functionality.pk,
        configuration_revision_id=revision.pk,
        knowledge_base_id=knowledge_base.pk,
        knowledge_base_index_id=index.pk,
        configuration_cache_token=configuration_revision_cache_token(revision),
        assistant_configuration=build_assistant_configuration(revision),
        vector_store_configuration=VectorStoreConfiguration(
            implementation=revision.knowledge_settings.vector_store_implementation,
            storage_identifier=index.storage_identifier,
        ),
    )
