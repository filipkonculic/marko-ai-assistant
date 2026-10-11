type RagAvailability = 'available' | 'unavailable'
type RagRebuildStatus = 'idle' | 'processing' | 'failed'

export interface Functionality {
  id: number
  code: string
  name: string
  description: string
  is_active: boolean
  availability: RagAvailability
  rebuild_status: RagRebuildStatus
  active_profile_id: number | null
  active_revision_id: number | null
  knowledge_base_id: number | null
  active_index_id: number | null
  has_draft: boolean
}

export interface ConfigurationProfile {
  id: number
  functionality_code: string
  name: string
  description: string
  current_revision_id: number | null
  created_at: string
  updated_at: string
}

type RevisionStatus = 'draft' | 'processing' | 'ready' | 'failed' | 'archived'

export interface ConfigurationRevision {
  id: number
  profile_id: number
  version: number
  status: RevisionStatus
  based_on_id: number | null
  system_rules: string
  fallback_answer: string
  llm_endpoint: number | null
  llm_model_name: string
  llm_temperature: number | null
  llm_max_tokens: number | null
  llm_timeout_seconds: number | null
  retrieval_top_k: number | null
  min_relevance_score: number | null
  use_reranking: boolean
  reranker_model: number | null
  rerank_top_k: number | null
  min_rerank_score: number | null
  use_rerank_score_margin: boolean
  rerank_score_margin: number | null
  embedding_model: number | null
  chunk_size: number | null
  vector_store_implementation: string
  created_by_username: string | null
  activated_by_username: string | null
  activated_at: string | null
  activation_error: string
  created_at: string
}

export type RevisionPayload = Pick<
  ConfigurationRevision,
  | 'system_rules'
  | 'fallback_answer'
  | 'llm_endpoint'
  | 'llm_model_name'
  | 'llm_temperature'
  | 'llm_max_tokens'
  | 'llm_timeout_seconds'
  | 'retrieval_top_k'
  | 'min_relevance_score'
  | 'use_reranking'
  | 'reranker_model'
  | 'rerank_top_k'
  | 'min_rerank_score'
  | 'use_rerank_score_margin'
  | 'rerank_score_margin'
  | 'embedding_model'
  | 'chunk_size'
  | 'vector_store_implementation'
>

export interface LlmEndpoint {
  id: number
  name: string
  base_url: string
  has_api_key: boolean
  is_active: boolean
  last_check_status: 'unknown' | 'available' | 'unavailable'
  last_checked_at: string | null
  last_check_error: string
  created_at: string
  updated_at: string
}

export interface LlmEndpointPayload {
  name: string
  base_url: string
  api_key?: string
  is_active: boolean
}

export interface ModelCatalogEntry {
  id: number
  model_id: string
  display_name: string
  description: string
  is_active: boolean
}

export interface RevisionImpact {
  revision_id: number
  functionality_code: string
  profile_id: number
  active_profile_id: number | null
  active_revision_id: number | null
  changed_fields: string[]
  index_relevant_changes: string[]
  requires_reindex: boolean
  knowledge_bases: Array<{ id: number; name: string; active_index_id: number | null }>
}
