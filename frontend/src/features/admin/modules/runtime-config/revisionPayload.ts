import type { ConfigurationRevision, RevisionPayload } from './types'

export function createRevisionPayload(revision?: ConfigurationRevision | null): RevisionPayload {
  const payload: RevisionPayload = {
    llm_endpoint: revision?.llm_endpoint ?? null,
    llm_model_name: revision?.llm_model_name ?? '',
    llm_temperature: revision?.llm_temperature ?? null,
    llm_max_tokens: revision?.llm_max_tokens ?? null,
    llm_timeout_seconds: revision?.llm_timeout_seconds ?? null,
  }
  if (revision?.knowledge_settings) {
    payload.knowledge_settings = { ...revision.knowledge_settings }
  }
  return payload
}
