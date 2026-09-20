export interface Group {
  id: number
  name: string
}

export interface KnowledgeDocument {
  id: number
  title: string
  description: string
  is_active: boolean
  allowed_groups: Group[]
  created_at: string
  updated_at: string
}

export type DocumentVersionStatus = 'pending' | 'processing' | 'ready' | 'failed'

export interface DocumentVersion {
  id: number
  document_id: number
  version_number: number
  original_filename: string
  status: DocumentVersionStatus
  is_active: boolean
  processing_error: string
  chunk_count: number
  created_at: string
  processed_at: string | null
}

export interface DocumentPayload {
  title: string
  description: string
  is_active: boolean
  allowed_group_ids: number[]
}
