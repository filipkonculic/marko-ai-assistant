import { refreshCsrfToken, request } from '../../../../../services/http'
import type {
  ConfigurationProfile,
  ConfigurationRevision,
  Functionality,
  LlmEndpoint,
  LlmEndpointPayload,
  ModelCatalogEntry,
  RevisionImpact,
  RevisionPayload,
} from '../types'

const basePath = '/runtime-config'

async function mutate<T>(
  path: string,
  method: 'POST' | 'PATCH',
  body?: unknown,
  timeoutMs?: number,
) {
  await refreshCsrfToken()
  return request<T>(`${basePath}${path}`, { method, body, timeoutMs })
}

export const listFunctionalities = () => request<Functionality[]>(`${basePath}/functionalities/`)
export const getFunctionality = (code: string) =>
  request<Functionality>(`${basePath}/functionalities/${encodeURIComponent(code)}/`)
export const listProfiles = (code: string) =>
  request<ConfigurationProfile[]>(
    `${basePath}/profiles/?functionality_code=${encodeURIComponent(code)}`,
  )
export const getProfile = (profileId: number) =>
  request<ConfigurationProfile>(`${basePath}/profiles/${profileId}/`)
export const createProfile = (code: string, name: string, description: string) =>
  mutate<ConfigurationProfile>('/profiles/', 'POST', {
    functionality_code: code,
    name,
    description,
  })
export const updateProfile = (profileId: number, name: string, description: string) =>
  mutate<ConfigurationProfile>(`/profiles/${profileId}/`, 'PATCH', { name, description })
export async function deleteProfile(profileId: number) {
  await refreshCsrfToken()
  return request<void>(`${basePath}/profiles/${profileId}/`, { method: 'DELETE' })
}
export const listRevisions = (profileId: number) =>
  request<ConfigurationRevision[]>(`${basePath}/revisions/?profile_id=${profileId}`)
export const createDraft = (profileId: number) =>
  mutate<ConfigurationRevision>(`/profiles/${profileId}/draft/`, 'POST')
export const updateRevision = (revisionId: number, payload: RevisionPayload) =>
  mutate<ConfigurationRevision>(`/revisions/${revisionId}/`, 'PATCH', payload)
export const getRevisionImpact = (revisionId: number) =>
  request<RevisionImpact>(`${basePath}/revisions/${revisionId}/impact/`)
export const activateRevision = (revisionId: number) =>
  mutate<{ revision_id: number; reindexed: boolean; active_index_id: number | null }>(
    `/revisions/${revisionId}/activate/`,
    'POST',
    undefined,
    180000,
  )

export const listLlmEndpoints = () => request<LlmEndpoint[]>(`${basePath}/llm-endpoints/`)
export const getLlmEndpoint = (id: number) =>
  request<LlmEndpoint>(`${basePath}/llm-endpoints/${id}/`)
export const createLlmEndpoint = (payload: LlmEndpointPayload) =>
  mutate<LlmEndpoint>('/llm-endpoints/', 'POST', payload)
export const updateLlmEndpoint = (id: number, payload: Partial<LlmEndpointPayload>) =>
  mutate<LlmEndpoint>(`/llm-endpoints/${id}/`, 'PATCH', payload)
export async function deleteLlmEndpoint(id: number) {
  await refreshCsrfToken()
  return request<void>(`${basePath}/llm-endpoints/${id}/`, { method: 'DELETE' })
}
export const checkLlmEndpoint = (id: number) =>
  mutate<{
    endpoint_id: number
    available: boolean
    models: string[]
    error: string
    checked_at: string
  }>(`/llm-endpoints/${id}/check/`, 'POST')
export const listEmbeddingModels = () =>
  request<ModelCatalogEntry[]>(`${basePath}/embedding-models/`)
export const listRerankerModels = () => request<ModelCatalogEntry[]>(`${basePath}/reranker-models/`)
