from dataclasses import dataclass

from assistant.llm.base import LanguageModelClient
from assistant.prompts import build_prompt
from assistant.sources import AnswerSource, SourceSelectionStatus, get_chunk_sources
from config.assistant_configuration import AssistantConfiguration
from rag.reranking import select_within_score_margin
from rag.retrieval import RetrievalService


class FallbackReason:
    NO_RETRIEVAL_RESULTS = "no_retrieval_results"
    NO_RERANK_RESULTS = "no_rerank_results"
    MODEL_FALLBACK = "model_fallback"


@dataclass(frozen=True)
class AnswerResult:
    answer: str
    sources: list[AnswerSource]
    fallback_reason: str = ""


def _select_reranked_candidates(
    candidates: list[dict],
    top_k: int,
    min_score: float | None,
) -> tuple[list[dict], list[dict]]:
    selected = []
    assessed = []
    for candidate in candidates:
        if min_score is not None and candidate["rerank_score"] < min_score:
            status = SourceSelectionStatus.BELOW_RERANK_THRESHOLD
        elif len(selected) >= top_k:
            status = SourceSelectionStatus.OUTSIDE_RERANK_LIMIT
        else:
            status = SourceSelectionStatus.USED
            selected.append(candidate)
        assessed.append({**candidate, "selection_status": status})
    return selected, assessed


def _apply_score_margin(
    selected: list[dict],
    assessed: list[dict],
    enabled: bool,
    margin: float | None,
) -> tuple[list[dict], list[dict]]:
    context = select_within_score_margin(selected, enabled, margin)
    context_ids = {candidate["chunk_id"] for candidate in context}
    assessed = [
        {
            **candidate,
            "selection_status": (
                SourceSelectionStatus.USED
                if candidate["chunk_id"] in context_ids
                else SourceSelectionStatus.OUTSIDE_SCORE_MARGIN
            ),
        }
        if candidate["selection_status"] == SourceSelectionStatus.USED
        else candidate
        for candidate in assessed
    ]
    return context, assessed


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
            return AnswerResult(
                self.configuration.fallback_answer,
                [],
                FallbackReason.NO_RETRIEVAL_RESULTS,
            )

        if self.reranker is not None:
            ranked = self.reranker.rerank(
                question,
                candidates,
            )
            selected, assessed = _select_reranked_candidates(
                ranked,
                self.configuration.rerank_top_k,
                self.configuration.min_rerank_score,
            )
            if not selected:
                return AnswerResult(
                    self.configuration.fallback_answer,
                    get_chunk_sources(assessed),
                    FallbackReason.NO_RERANK_RESULTS,
                )
            context, assessed = _apply_score_margin(
                selected,
                assessed,
                self.configuration.use_rerank_score_margin,
                self.configuration.rerank_score_margin,
            )
        else:
            context = candidates
            assessed = [
                {
                    **candidate,
                    "selection_status": SourceSelectionStatus.USED,
                }
                for candidate in candidates
            ]

        prompt = build_prompt(
            question,
            context,
            self.configuration.system_prompt,
            self.configuration.fallback_answer,
        )
        answer = self.generator.generate(prompt)
        sources = get_chunk_sources(assessed)
        if answer == self.configuration.fallback_answer:
            return AnswerResult(answer, sources, FallbackReason.MODEL_FALLBACK)
        return AnswerResult(answer, sources)
