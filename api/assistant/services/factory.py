from functools import lru_cache

from django.conf import settings

from assistant.llm import OpenAICompatibleClient
from assistant.services.answering import AssistantService
from config.assistant_configuration import AssistantConfiguration
from rag.reranking import CrossEncoderReranker
from rag.retrieval import RetrievalService


@lru_cache(maxsize=1)
def get_assistant_service() -> AssistantService:
    configuration = AssistantConfiguration.from_environment(settings.BASE_DIR)
    retrieval = RetrievalService.from_configuration(configuration)
    reranker = (
        CrossEncoderReranker(configuration.reranker_model_name)
        if configuration.use_reranking
        else None
    )
    language_model = OpenAICompatibleClient(
        url=configuration.openai_compatible_url,
        model_name=configuration.llm_model_name,
        temperature=configuration.llm_temperature,
        max_tokens=configuration.llm_max_tokens,
        timeout_seconds=configuration.llm_timeout_seconds,
    )
    return AssistantService(configuration, retrieval, language_model, reranker)
