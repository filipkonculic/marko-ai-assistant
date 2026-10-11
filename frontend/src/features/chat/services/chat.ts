import { refreshCsrfToken, request } from '../../../services/http'
import type { ChatFunctionality, Conversation, ConversationDetail, MessageExchange } from '../types'

export const listFunctionalities = () => request<ChatFunctionality[]>('/chat/functionalities/')

export const listConversations = () => request<Conversation[]>('/chat/conversations/')

export const getConversation = (conversationId: number) =>
  request<ConversationDetail>(`/chat/conversations/${conversationId}/`)

export async function createConversation() {
  await refreshCsrfToken()
  return request<ConversationDetail>('/chat/conversations/', { method: 'POST' })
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
