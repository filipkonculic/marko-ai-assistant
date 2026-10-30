import type { CalendarEventProposal } from '../../../calendar/types'

export type FeedbackRating = 'like' | 'dislike'
export type FeedbackSourceSelectionStatus =
  'used' | 'below_rerank_threshold' | 'outside_rerank_limit' | 'outside_score_margin'

export interface FeedbackUser {
  id: number
  username: string
  is_active: boolean
}

export interface FeedbackFunctionality {
  name: string
  uses_knowledge_base: boolean
}

export interface FeedbackConfigurationSummary {
  id: number
  version: number
  profile_id: number
  profile_name: string
  profile_is_active: boolean
  functionality_code: string
}

export interface FeedbackIndex {
  id: number
}

export interface FeedbackSource {
  chunk_id: string
  chunk_position: number
  section_title: string
  text: string
  embedding_score: number | null
  rerank_score: number | null
  selection_status: FeedbackSourceSelectionStatus
  document_id: number
  document_title: string
  version_number: number
}

export interface FeedbackCalendarProposal extends CalendarEventProposal {
  initial_values: Record<string, unknown>
  destination_calendar_display_name: string
}

export interface FeedbackListItem {
  id: number
  rating: FeedbackRating
  username: string
  question: string
  functionality_name: string
  created_at: string
}

export interface FeedbackDetail {
  id: number
  rating: FeedbackRating
  user: FeedbackUser
  conversation_id: number
  conversation_title: string
  conversation_is_active: boolean
  question: string
  answer: string
  duration_ms: number | null
  functionality: FeedbackFunctionality
  configuration: FeedbackConfigurationSummary | null
  fallback_reason: string
  updated_at: string
  index: FeedbackIndex | null
  sources: FeedbackSource[]
  calendar_proposal: FeedbackCalendarProposal | null
}
