from django.conf import settings
from sentence_transformers import CrossEncoder


class CrossEncoderReranker:
    def __init__(self, model_name: str):
        self.model = CrossEncoder(
            model_name,
            cache_folder=str(settings.MODEL_CACHE_ROOT),
        )

    def rerank(
        self,
        query: str,
        candidates: list[dict],
        top_k: int,
        min_score: float | None,
    ) -> list[dict]:
        scores = self.model.predict(
            [(query, candidate["text"]) for candidate in candidates]
        )
        reranked = []
        for candidate, score in zip(candidates, scores):
            item = dict(candidate)
            item["rerank_score"] = float(score)
            reranked.append(item)
        reranked.sort(key=lambda item: item["rerank_score"], reverse=True)

        results = []
        for item in reranked:
            if min_score is not None and item["rerank_score"] < min_score:
                continue
            results.append(item)
            if len(results) >= top_k:
                break
        return results


def select_within_score_margin(
    chunks: list[dict],
    enabled: bool,
    margin: float | None,
) -> list[dict]:
    if not enabled:
        return chunks
    top_score = chunks[0]["rerank_score"]
    if margin is None:
        return [chunks[0]]
    return [
        chunk
        for chunk in chunks
        if chunk["rerank_score"] >= top_score - margin
    ]
