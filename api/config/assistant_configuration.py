from dataclasses import dataclass
from pathlib import Path

from config.environment import Environment


@dataclass(frozen=True)
class AssistantConfiguration:
    fallback_answer: str
    system_rules: str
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
    llm_model_name: str
    llm_temperature: float
    llm_max_tokens: int
    llm_timeout_seconds: int

    @classmethod
    def from_environment(cls, base_dir: Path) -> "AssistantConfiguration":
        environment = Environment(base_dir)
        return cls(
            fallback_answer=environment.string("FALLBACK_ANSWER"),
            system_rules=environment.string("SYSTEM_RULES"),
            retrieval_index=environment.string("RETRIEVAL_INDEX"),
            chunk_size=environment.integer("RAG_CHUNK_SIZE"),
            embedding_model_name=environment.string("EMBEDDING_MODEL_NAME"),
            retrieval_top_k=environment.integer("RETRIEVAL_TOP_K"),
            min_relevance_score=environment.optional_number(
                "MIN_RELEVANCE_SCORE"
            ),
            use_reranking=environment.boolean("USE_RERANKING"),
            reranker_model_name=environment.string("RERANKER_MODEL_NAME"),
            rerank_top_k=environment.integer("RERANK_TOP_K"),
            min_rerank_score=environment.optional_number("MIN_RERANK_SCORE"),
            use_rerank_score_margin=environment.boolean(
                "USE_RERANK_SCORE_MARGIN"
            ),
            rerank_score_margin=environment.optional_number(
                "RERANK_SCORE_MARGIN"
            ),
            openai_compatible_url=environment.string("OPENAI_COMPATIBLE_URL"),
            llm_model_name=environment.string("LLM_MODEL_NAME"),
            llm_temperature=environment.number("LLM_TEMPERATURE"),
            llm_max_tokens=environment.integer("LLM_MAX_TOKENS"),
            llm_timeout_seconds=environment.integer("LLM_TIMEOUT_SECONDS"),
        )
