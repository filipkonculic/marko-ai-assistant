from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

from django.test import SimpleTestCase

from assistant.services.answering import AssistantService, FallbackReason
from assistant.sources import SourceSelectionStatus


def _configuration(**overrides):
    values = {
        "fallback_answer": "Nemam odgovor.",
        "system_prompt": "Odgovori samo iz konteksta.",
        "retrieval_top_k": 5,
        "min_relevance_score": 0.25,
        "rerank_top_k": 2,
        "min_rerank_score": 0.5,
        "use_rerank_score_margin": False,
        "rerank_score_margin": None,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _candidate(**overrides):
    values = {
        "chunk_id": str(uuid4()),
        "document_title": "Pravilnik",
        "source_document": "pravilnik.pdf",
        "section_title": "Član 1",
        "text": "Relevantni sadržaj.",
        "embedding_score": 0.9,
    }
    values.update(overrides)
    return values


class AssistantServiceRegressionTests(SimpleTestCase):
    def test_returns_fallback_without_calling_model_when_retrieval_is_empty(self):
        retrieval = Mock()
        retrieval.search.return_value = []
        generator = Mock()
        service = AssistantService(_configuration(), retrieval, generator)

        result = service.answer("Pitanje", user=object())

        self.assertEqual(result.answer, "Nemam odgovor.")
        self.assertEqual(result.sources, [])
        self.assertEqual(
            result.fallback_reason,
            FallbackReason.NO_RETRIEVAL_RESULTS,
        )
        generator.generate.assert_not_called()

    def test_generates_answer_from_retrieved_context(self):
        candidate = _candidate()
        retrieval = Mock()
        retrieval.search.return_value = [candidate]
        generator = Mock()
        generator.generate.return_value = "Odgovor iz dokumenta."
        service = AssistantService(_configuration(), retrieval, generator)
        user = object()

        result = service.answer("Pitanje", user=user)

        self.assertEqual(result.answer, "Odgovor iz dokumenta.")
        self.assertEqual(result.fallback_reason, "")
        self.assertEqual(len(result.sources), 1)
        self.assertEqual(
            result.sources[0].selection_status,
            SourceSelectionStatus.USED,
        )
        retrieval.search.assert_called_once_with(
            "Pitanje",
            user,
            top_k=5,
            min_score=0.25,
        )
        generator.generate.assert_called_once()

    def test_returns_fallback_when_reranking_rejects_all_candidates(self):
        candidate = _candidate()
        ranked = [{**candidate, "rerank_score": 0.2}]
        retrieval = Mock()
        retrieval.search.return_value = [candidate]
        reranker = Mock()
        reranker.rerank.return_value = ranked
        generator = Mock()
        service = AssistantService(
            _configuration(min_rerank_score=0.5),
            retrieval,
            generator,
            reranker,
        )

        result = service.answer("Pitanje", user=object())

        self.assertEqual(result.answer, "Nemam odgovor.")
        self.assertEqual(result.fallback_reason, FallbackReason.NO_RERANK_RESULTS)
        self.assertEqual(
            result.sources[0].selection_status,
            SourceSelectionStatus.BELOW_RERANK_THRESHOLD,
        )
        generator.generate.assert_not_called()

    def test_marks_model_fallback_and_preserves_assessed_sources(self):
        candidate = _candidate()
        retrieval = Mock()
        retrieval.search.return_value = [candidate]
        generator = Mock()
        generator.generate.return_value = "Nemam odgovor."
        service = AssistantService(_configuration(), retrieval, generator)

        result = service.answer("Pitanje", user=object())

        self.assertEqual(result.fallback_reason, FallbackReason.MODEL_FALLBACK)
        self.assertEqual(len(result.sources), 1)
