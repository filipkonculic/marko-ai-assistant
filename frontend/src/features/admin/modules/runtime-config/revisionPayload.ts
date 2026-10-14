import type { ConfigurationRevision, RevisionPayload } from './types'

export function createRevisionPayload(revision?: ConfigurationRevision | null): RevisionPayload {
  return {
    system_rules: revision?.system_rules ?? '',
    fallback_answer: revision?.fallback_answer ?? '',
    llm_endpoint: revision?.llm_endpoint ?? null,
    llm_model_name: revision?.llm_model_name ?? '',
    llm_temperature: revision?.llm_temperature ?? null,
    llm_max_tokens: revision?.llm_max_tokens ?? null,
    llm_timeout_seconds: revision?.llm_timeout_seconds ?? null,
    retrieval_top_k: revision?.retrieval_top_k ?? null,
    min_relevance_score: revision?.min_relevance_score ?? null,
    use_reranking: revision?.use_reranking ?? false,
    reranker_model: revision?.reranker_model ?? null,
    rerank_top_k: revision?.rerank_top_k ?? null,
    min_rerank_score: revision?.min_rerank_score ?? null,
    use_rerank_score_margin: revision?.use_rerank_score_margin ?? false,
    rerank_score_margin: revision?.rerank_score_margin ?? null,
    embedding_model: revision?.embedding_model ?? null,
    chunk_size: revision?.chunk_size ?? null,
    vector_store_implementation: revision?.vector_store_implementation ?? '',
  }
}
