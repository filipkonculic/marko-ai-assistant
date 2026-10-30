from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from rag.reranking import CrossEncoderReranker, select_within_score_margin


class RerankingTests(SimpleTestCase):
    @patch("rag.reranking.CrossEncoder")
    def test_cross_encoder_scores_and_orders_candidates(self, cross_encoder):
        model = Mock()
        model.predict.return_value = [0.2, 0.9]
        cross_encoder.return_value = model
        reranker = CrossEncoderReranker("test-model")

        result = reranker.rerank(
            "upit",
            [{"text": "slabiji"}, {"text": "bolji"}],
        )

        self.assertEqual([item["text"] for item in result], ["bolji", "slabiji"])
        self.assertEqual([item["rerank_score"] for item in result], [0.9, 0.2])

    def test_score_margin_keeps_only_close_results(self):
        chunks = [
            {"rerank_score": 0.9},
            {"rerank_score": 0.75},
            {"rerank_score": 0.4},
        ]

        result = select_within_score_margin(chunks, enabled=True, margin=0.2)

        self.assertEqual(result, chunks[:2])

    def test_disabled_margin_preserves_all_results(self):
        chunks = [{"rerank_score": 0.9}, {"rerank_score": 0.1}]

        self.assertIs(select_within_score_margin(chunks, False, None), chunks)
