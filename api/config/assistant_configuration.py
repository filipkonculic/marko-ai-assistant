from dataclasses import dataclass


@dataclass(frozen=True)
class AssistantConfiguration:
    fallback_answer: str
    system_prompt: str
    retrieval_index: str
    chunk_size: int
    embedding_model_name: str
    retrieval_top_k: int
    min_relevance_score: float | None
    use_reranking: bool
    reranker_model_name: str
    rerank_top_k: int
    min_rerank_score: float | None
    use_rerank_score_margin: bool
    rerank_score_margin: float | None
    openai_compatible_url: str
    llm_api_key: str
    llm_model_name: str
    llm_temperature: float
    llm_max_tokens: int
    llm_timeout_seconds: int
