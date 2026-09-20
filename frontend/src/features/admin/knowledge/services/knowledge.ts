import { refreshCsrfToken, request } from '../../../../services/http'
import type { DocumentPayload, DocumentVersion, Group, KnowledgeDocument } from '../types'

export const listGroups = () => request<Group[]>('/knowledge/groups/')

export const listDocuments = () => request<KnowledgeDocument[]>('/knowledge/documents/')

export const getDocument = (documentId: number) =>
  request<KnowledgeDocument>(`/knowledge/documents/${documentId}/`)

export async function createDocument(payload: DocumentPayload) {
  await refreshCsrfToken()
  return request<KnowledgeDocument>('/knowledge/documents/', { method: 'POST', body: payload })
}

export async function updateDocument(documentId: number, payload: DocumentPayload) {
  await refreshCsrfToken()
  return request<KnowledgeDocument>(`/knowledge/documents/${documentId}/`, {
    method: 'PATCH',
    body: payload,
  })
}

export const listDocumentVersions = (documentId: number) =>
  request<DocumentVersion[]>(`/knowledge/documents/${documentId}/versions/`)

export async function uploadDocumentVersion(documentId: number, file: File) {
  await refreshCsrfToken()
  const body = new FormData()
  body.append('file', file)
  return request<DocumentVersion>(`/knowledge/documents/${documentId}/versions/`, {
    method: 'POST',
    body,
    timeoutMs: 60000,
  })
}

export async function ingestDocumentVersion(versionId: number) {
  await refreshCsrfToken()
  return request<{ version: DocumentVersion; processed_chunk_count: number }>(
    `/knowledge/document-versions/${versionId}/ingest/`,
    { method: 'POST', timeoutMs: 180000 },
  )
}
