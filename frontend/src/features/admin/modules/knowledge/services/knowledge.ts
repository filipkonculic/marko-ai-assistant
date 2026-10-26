import { refreshCsrfToken, request } from '../../../../../services/http'
import type {
  DocumentMembership,
  DocumentPayload,
  DocumentVersion,
  KnowledgeDocument,
} from '../types'

export const listDocuments = () => request<KnowledgeDocument[]>('/knowledge/documents/')

export const listFunctionalityDocumentMemberships = (functionalityCode: string) =>
  request<DocumentMembership[]>(
    `/knowledge/document-memberships/?functionality_code=${encodeURIComponent(functionalityCode)}`,
  )

export const getDocument = (documentId: number) =>
  request<KnowledgeDocument>(`/knowledge/documents/${documentId}/`)

export async function createDocument(payload: DocumentPayload) {
  await refreshCsrfToken()
  return request<KnowledgeDocument>('/knowledge/documents/', {
    method: 'POST',
    body: payload,
  })
}

export async function addExistingDocumentsToFunctionality(
  documentIds: number[],
  functionalityCode: string,
) {
  await refreshCsrfToken()
  return request<{
    memberships: DocumentMembership[]
    created_count: number
    existing_count: number
  }>('/knowledge/document-memberships/', {
    method: 'POST',
    body: { document_ids: documentIds, functionality_code: functionalityCode },
    timeoutMs: 180000,
  })
}

export async function removeDocumentsFromFunctionality(
  documentIds: number[],
  functionalityCode: string,
) {
  await refreshCsrfToken()
  return request<void>('/knowledge/document-memberships/', {
    method: 'DELETE',
    body: { document_ids: documentIds, functionality_code: functionalityCode },
    timeoutMs: 180000,
  })
}

export async function updateDocument(documentId: number, payload: DocumentPayload) {
  await refreshCsrfToken()
  return request<KnowledgeDocument>(`/knowledge/documents/${documentId}/`, {
    method: 'PATCH',
    body: payload,
  })
}

export async function deleteDocument(documentId: number) {
  await refreshCsrfToken()
  return request<void>(`/knowledge/documents/${documentId}/`, { method: 'DELETE' })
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

export async function activateDocumentVersion(versionId: number) {
  await refreshCsrfToken()
  return request<{
    version: DocumentVersion
    processed_chunk_count: number
    rebuilt_knowledge_base_count: number
  }>(`/knowledge/document-versions/${versionId}/activate/`, {
    method: 'POST',
    timeoutMs: 180000,
  })
}
