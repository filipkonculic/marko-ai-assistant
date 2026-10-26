import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import * as chat from '../services/chat'
import { errorMessage } from '../../../services/http'
import type { Conversation, ConversationDetail, MessageRating } from '../types'

export const useChatStore = defineStore('chat', () => {
  const conversations = ref<Conversation[]>([])
  const currentConversation = ref<ConversationDetail | null>(null)
  const loading = ref(false)
  const creatingConversation = ref(false)
  const sendingConversationIds = ref<number[]>([])
  const ratingMessageIds = ref<number[]>([])
  const sending = computed(() => {
    if (!currentConversation.value) return creatingConversation.value
    return sendingConversationIds.value.includes(currentConversation.value.id)
  })
  const loadError = ref('')
  const sendError = ref('')
  const ratingError = ref('')
  let selectionRevision = 0

  function upsertConversation(conversation: Conversation) {
    conversations.value = [
      conversation,
      ...conversations.value.filter((item) => item.id !== conversation.id),
    ].sort((left, right) => right.updated_at.localeCompare(left.updated_at))
  }

  async function loadConversations() {
    loadError.value = ''
    try {
      conversations.value = await chat.listConversations()
    } catch (error) {
      loadError.value = errorMessage(error)
    }
  }

  async function loadConversation(conversationId: number) {
    const revision = ++selectionRevision
    loading.value = true
    loadError.value = ''
    try {
      const conversation = await chat.getConversation(conversationId)
      if (selectionRevision === revision) currentConversation.value = conversation
      if (conversation.can_interact) upsertConversation(conversation)
    } catch (error) {
      if (selectionRevision === revision) {
        currentConversation.value = null
        loadError.value = errorMessage(error)
      }
      throw error
    } finally {
      if (selectionRevision === revision) loading.value = false
    }
  }

  async function renameConversation(conversationId: number, title: string) {
    const updated = await chat.renameConversation(conversationId, title)
    if (currentConversation.value?.id === conversationId) {
      currentConversation.value.title = updated.title
      currentConversation.value.updated_at = updated.updated_at
    }
    upsertConversation(updated)
  }

  async function deleteConversation(conversationId: number) {
    await chat.deleteConversation(conversationId)
    conversations.value = conversations.value.filter((item) => item.id !== conversationId)
    if (currentConversation.value?.id === conversationId) startNewConversation()
  }

  function startNewConversation() {
    selectionRevision += 1
    currentConversation.value = null
    loading.value = false
    loadError.value = ''
    sendError.value = ''
  }

  async function submitMessage(content: string, functionalityCode: string): Promise<number> {
    let conversation = currentConversation.value
    if (conversation && !conversation.can_interact) {
      throw new Error('Razgovor je dostupan samo za pregled.')
    }
    const submittedAtRevision = selectionRevision
    if (
      (!conversation && creatingConversation.value) ||
      (conversation && sendingConversationIds.value.includes(conversation.id))
    ) {
      throw new Error('A message is already being sent in this conversation.')
    }
    if (!conversation) creatingConversation.value = true
    sendError.value = ''

    try {
      if (!conversation) {
        conversation = await chat.createConversation()
        if (selectionRevision === submittedAtRevision) {
          currentConversation.value = conversation
        }
        upsertConversation(conversation)
        sendingConversationIds.value.push(conversation.id)
        creatingConversation.value = false
      } else {
        sendingConversationIds.value.push(conversation.id)
      }

      const temporaryId = -Date.now()
      const createdAt = new Date().toISOString()
      conversation.messages.push(
        {
          id: temporaryId,
          role: 'user',
          content,
          sequence_number: conversation.messages.length + 1,
          status: 'completed',
          error_code: '',
          rating: null,
          sources: [],
          created_at: createdAt,
          completed_at: createdAt,
        },
        {
          id: temporaryId - 1,
          role: 'assistant',
          content: '',
          sequence_number: conversation.messages.length + 2,
          status: 'pending',
          error_code: '',
          rating: null,
          sources: [],
          created_at: createdAt,
          completed_at: null,
        },
      )
      conversation.title ||= content.split('\n')[0]?.trim().slice(0, 80) || 'Novi razgovor'
      upsertConversation(conversation)

      const exchange = await chat.sendMessage(conversation.id, content, functionalityCode)
      conversation.messages = conversation.messages.filter(
        (message) => message.id !== temporaryId && message.id !== temporaryId - 1,
      )
      conversation.messages.push(exchange.user_message, exchange.assistant_message)
      conversation.updated_at = exchange.assistant_message.completed_at ?? new Date().toISOString()
      upsertConversation(conversation)
      return conversation.id
    } catch (error) {
      if (
        (!conversation && !currentConversation.value) ||
        currentConversation.value?.id === conversation?.id
      ) {
        sendError.value = errorMessage(error)
      }
      if (conversation) {
        try {
          const refreshed = await chat.getConversation(conversation.id)
          if (currentConversation.value?.id === conversation.id) {
            currentConversation.value = refreshed
          }
          upsertConversation(refreshed)
        } catch {
          // Keep the original send error and the last usable conversation state.
        }
      }
      throw error
    } finally {
      creatingConversation.value = false
      if (conversation) {
        const conversationId = conversation.id
        sendingConversationIds.value = sendingConversationIds.value.filter(
          (sendingConversationId) => sendingConversationId !== conversationId,
        )
      }
    }
  }

  async function toggleMessageRating(messageId: number, rating: MessageRating) {
    if (!currentConversation.value?.can_interact) return
    const message = currentConversation.value?.messages.find((item) => item.id === messageId)
    if (!message || ratingMessageIds.value.includes(messageId)) return

    const previousRating = message.rating
    const nextRating = message.rating === rating ? null : rating
    ratingMessageIds.value.push(messageId)
    ratingError.value = ''
    message.rating = nextRating
    try {
      if (nextRating === null) await chat.removeMessageRating(messageId)
      else await chat.setMessageRating(messageId, nextRating)
    } catch (error) {
      message.rating = previousRating
      ratingError.value = errorMessage(error)
    } finally {
      ratingMessageIds.value = ratingMessageIds.value.filter((id) => id !== messageId)
    }
  }

  return {
    conversations,
    currentConversation,
    loading,
    sending,
    loadError,
    sendError,
    ratingError,
    loadConversations,
    loadConversation,
    renameConversation,
    deleteConversation,
    startNewConversation,
    submitMessage,
    toggleMessageRating,
  }
})
