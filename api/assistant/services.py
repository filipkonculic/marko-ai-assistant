from dataclasses import dataclass
from functools import lru_cache

from django.conf import settings

from assistant.llm import OpenAICompatibleClient
from assistant.prompts import build_prompt
from assistant.sources import get_chunk_sources
from config.assistant_configuration import AssistantConfiguration
from assistant.llm.base import LanguageModelClient
from rag.reranking import CrossEncoderReranker, select_within_score_margin
from rag.retrieval import RetrievalService


@dataclass(frozen=True)
class AnswerResult:
    answer: str
    sources: list[str]


class AssistantService:
    def __init__(
        self,
        configuration: AssistantConfiguration,
        retrieval: RetrievalService,
        generator: LanguageModelClient,
        reranker=None,
    ):
        self.configuration = configuration
        self.retrieval = retrieval
        self.generator = generator
        self.reranker = reranker

    def answer(self, question: str) -> AnswerResult:
        candidates = self.retrieval.search(
            question,
            top_k=self.configuration.retrieval_top_k,
            min_score=self.configuration.min_relevance_score,
        )
        if not candidates:
            return AnswerResult(self.configuration.fallback_answer, [])

        if self.reranker is not None:
            ranked = self.reranker.rerank(
                question,
                candidates,
                top_k=self.configuration.rerank_top_k,
                min_score=self.configuration.min_rerank_score,
            )
            if not ranked:
                return AnswerResult(self.configuration.fallback_answer, [])
            context = select_within_score_margin(
                ranked,
                self.configuration.use_rerank_score_margin,
                self.configuration.rerank_score_margin,
            )
        else:
            context = candidates

        prompt = build_prompt(
            question,
            context,
            self.configuration.system_rules,
        )
        answer = self.generator.generate(prompt)
        if answer == self.configuration.fallback_answer:
            return AnswerResult(answer, [])
        return AnswerResult(answer, get_chunk_sources(context))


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
