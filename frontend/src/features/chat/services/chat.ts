import { refreshCsrfToken, request } from '../../../services/http'
import type {
  ChatFunctionality,
  Conversation,
  ConversationDetail,
  MessageExchange,
  MessageRating,
} from '../types'

export const listFunctionalities = () => request<ChatFunctionality[]>('/chat/functionalities/')

export const listConversations = () => request<Conversation[]>('/chat/conversations/')

export const getConversation = (conversationId: number) =>
  request<ConversationDetail>(`/chat/conversations/${conversationId}/`)

export async function createConversation() {
  await refreshCsrfToken()
  return request<ConversationDetail>('/chat/conversations/', { method: 'POST' })
}

export async function renameConversation(conversationId: number, title: string) {
  await refreshCsrfToken()
  return request<Conversation>(`/chat/conversations/${conversationId}/`, {
    method: 'PATCH',
    body: { title },
  })
}

export async function deleteConversation(conversationId: number) {
  await refreshCsrfToken()
  return request<void>(`/chat/conversations/${conversationId}/`, { method: 'DELETE' })
}

export async function sendMessage(
  conversationId: number,
  content: string,
  functionalityCode: string,
) {
  await refreshCsrfToken()
  return request<MessageExchange>(`/chat/conversations/${conversationId}/messages/`, {
    method: 'POST',
    body: { content, functionality_code: functionalityCode },
    timeoutMs: 180000,
  })
}

export async function setMessageRating(messageId: number, rating: MessageRating) {
  await refreshCsrfToken()
  return request<{ rating: MessageRating; created_at: string; updated_at: string }>(
    `/chat/messages/${messageId}/feedback/`,
    { method: 'PUT', body: { rating } },
  )
}

export async function removeMessageRating(messageId: number) {
  await refreshCsrfToken()
  return request<void>(`/chat/messages/${messageId}/feedback/`, { method: 'DELETE' })
}
