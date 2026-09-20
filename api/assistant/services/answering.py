from dataclasses import dataclass

from assistant.llm.base import LanguageModelClient
from assistant.prompts import build_prompt
from assistant.sources import AnswerSource, get_chunk_sources
from config.assistant_configuration import AssistantConfiguration
from rag.reranking import select_within_score_margin
from rag.retrieval import RetrievalService


@dataclass(frozen=True)
class AnswerResult:
    answer: str
    sources: list[AnswerSource]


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

    def answer(self, question: str, user) -> AnswerResult:
        candidates = self.retrieval.search(
            question,
            user,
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
