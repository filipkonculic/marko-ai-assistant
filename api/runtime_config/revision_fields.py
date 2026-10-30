COMMON_REVISION_EDITABLE_FIELDS = (
    "llm_endpoint",
    "llm_model_name",
    "llm_temperature",
    "llm_max_tokens",
    "llm_timeout_seconds",
)


KNOWLEDGE_REVISION_EDITABLE_FIELDS = (
    "system_prompt",
    "fallback_answer",
    "retrieval_top_k",
    "min_relevance_score",
    "use_reranking",
    "reranker_model",
    "rerank_top_k",
    "min_rerank_score",
    "use_rerank_score_margin",
    "rerank_score_margin",
    "embedding_model",
    "chunk_size",
    "vector_store_implementation",
)


INDEX_RELEVANT_REVISION_FIELDS = (
    "embedding_model",
    "chunk_size",
    "vector_store_implementation",
)
