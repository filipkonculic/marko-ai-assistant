import { refreshCsrfToken, request } from '../../../services/http'
import type { Conversation, ConversationDetail, MessageExchange } from '../types'

export const listConversations = () => request<Conversation[]>('/chat/conversations/')

export const getConversation = (conversationId: number) =>
  request<ConversationDetail>(`/chat/conversations/${conversationId}/`)

export async function createConversation() {
  await refreshCsrfToken()
  return request<ConversationDetail>('/chat/conversations/', { method: 'POST' })
}

export async function sendMessage(conversationId: number, content: string) {
  await refreshCsrfToken()
  return request<MessageExchange>(`/chat/conversations/${conversationId}/messages/`, {
    method: 'POST',
    body: { content },
    timeoutMs: 180000,
  })
}
