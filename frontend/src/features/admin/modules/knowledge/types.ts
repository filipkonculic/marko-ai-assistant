import type { Group } from '../groups/types'

export interface KnowledgeDocument {
  id: number
  title: string
  description: string
  is_active: boolean
  active_version_id: number | null
  allowed_groups: Group[]
  created_at: string
  updated_at: string
}

export interface DocumentVersion {
  id: number
  document_id: number
  version_number: number
  original_filename: string
  is_active: boolean
  created_at: string
}

export interface DocumentPayload {
  title: string
  description: string
  is_active: boolean
  allowed_group_ids: number[]
}

export interface DocumentMembership {
  id: number
  knowledge_base_id: number
  knowledge_base_name: string
  functionality_code: string
  document_id: number
  document: KnowledgeDocument
  added_by_username: string | null
  created_at: string
}
