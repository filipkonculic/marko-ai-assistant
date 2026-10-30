import type { CalendarEventProposal } from '../calendar/types'

export type ChatSource = string

export interface ChatFunctionality {
  code: string
  name: string
}

type MessageRole = 'user' | 'assistant' | 'system'
type MessageStatus = 'pending' | 'completed' | 'failed'
export type MessageRating = 'like' | 'dislike'
export interface MessageSource {
  position: number
  chunk_id: string
  document_id: number
  document_version_id: number
  version_number: number
  document_title: string
  original_filename: string
  section_title: string
  text: string
}

export interface Message {
  id: number
  functionality_code: string
  role: MessageRole
  content: string
  sequence_number: number
  status: MessageStatus
  error_code: string
  rating: MessageRating | null
  sources: MessageSource[]
  calendar_proposal: CalendarEventProposal | null
  created_at: string
  completed_at: string | null
}

export interface Conversation {
  id: number
  title: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface ConversationDetail extends Conversation {
  can_interact: boolean
  messages: Message[]
}

export interface MessageExchange {
  user_message: Message
  assistant_message: Message
}
