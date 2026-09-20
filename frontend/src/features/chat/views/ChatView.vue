<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from '../../../components/ui/AppIcon.vue'
import { useAuthStore } from '../../auth/stores/auth'
import { getUserRoleLabel } from '../../auth/user'
import { errorMessage } from '../../../services/http'
import ChatComposer from '../components/ChatComposer.vue'
import ChatSidebar from '../components/ChatSidebar.vue'
import ChatWelcome from '../components/ChatWelcome.vue'
import ChatThread from '../components/ChatThread.vue'
import { useChatStore } from '../stores/chat'
import type { ChatSource } from '../types'

const auth = useAuthStore()
const chat = useChatStore()
const { conversations, currentConversation, loading, sending, loadError, sendError } =
  storeToRefs(chat)
const userRole = computed(() => getUserRoleLabel(auth.user))
const router = useRouter()
const route = useRoute()
const draft = ref('')
const source = ref<ChatSource>('documents')
const logoutError = ref('')
const composer = ref<InstanceType<typeof ChatComposer> | null>(null)
const chatEnd = ref<HTMLDivElement | null>(null)
const mobileMenu = ref<HTMLDialogElement | null>(null)
const menuOpen = ref(false)
let desktop: MediaQueryList | undefined
let navigationVersion = 0
const selectedConversationId = computed(() => {
  const value = Number(route.params.conversationId)
  return Number.isInteger(value) && value > 0 ? value : null
})
const hasConversation = computed(() => currentConversation.value !== null)

function openMenu() {
  mobileMenu.value?.showModal()
  menuOpen.value = true
}

function closeMenu() {
  mobileMenu.value?.close()
  menuOpen.value = false
}

function closeOnDesktop() {
  if (desktop?.matches) closeMenu()
}

async function newChat() {
  navigationVersion += 1
  chat.startNewConversation()
  draft.value = ''
  source.value = 'documents'
  closeMenu()
  await router.push({ name: 'chat', query: { new: '1' } })
  await nextTick()
  composer.value?.focus()
}

async function selectConversation(conversationId: number) {
  navigationVersion += 1
  closeMenu()
  await router.push({ name: 'conversation', params: { conversationId } })
}

async function submitMessage() {
  const content = draft.value.trim()
  if (!content || sending.value) return
  draft.value = ''
  const wasNewConversation = selectedConversationId.value === null
  const submittedAtNavigationVersion = navigationVersion
  try {
    const conversationId = await chat.submitMessage(content)
    if (
      wasNewConversation &&
      selectedConversationId.value === null &&
      navigationVersion === submittedAtNavigationVersion
    ) {
      await router.replace({ name: 'conversation', params: { conversationId } })
    }
  } catch {
    if (!draft.value) draft.value = content
  }
}

async function loadSelectedConversation(conversationId: number | null) {
  if (conversationId === null) {
    if (!sending.value) chat.startNewConversation()
    return
  }
  if (currentConversation.value?.id === conversationId) return
  try {
    await chat.loadConversation(conversationId)
  } catch {
    // The store exposes the user-facing error and keeps the route available for retry.
  }
}

async function logout() {
  if (auth.busy) return
  logoutError.value = ''
  try {
    await auth.logout()
    await router.replace({ name: 'login' })
  } catch (error) {
    logoutError.value = errorMessage(error)
  }
}

onMounted(() => {
  void chat.loadConversations()
  desktop = window.matchMedia('(min-width: 1024px)')
  desktop.addEventListener('change', closeOnDesktop)
})
watch(selectedConversationId, loadSelectedConversation, { immediate: true })
watch(
  () => {
    const messages = currentConversation.value?.messages
    const lastMessage = messages?.at(-1)
    return messages?.length ? `${messages.length}:${lastMessage?.id}:${lastMessage?.status}` : ''
  },
  async (messageState, previousMessageState) => {
    if (!messageState || messageState === previousMessageState) return
    await nextTick()
    chatEnd.value?.scrollIntoView({ behavior: 'smooth', block: 'end' })
  },
)
onUnmounted(() => {
  desktop?.removeEventListener('change', closeOnDesktop)
  mobileMenu.value?.close()
})
</script>

<template>
  <div class="flex min-h-dvh">
    <a
      href="#chat-question"
      class="sr-only z-50 rounded-control bg-surface p-3 text-label-md focus:not-sr-only focus:fixed focus:top-4 focus:left-4"
    >
      Pređi na pitanje
    </a>
    <aside
      aria-label="Bočni meni"
      class="sticky top-0 hidden h-dvh w-64 shrink-0 overflow-y-auto border-r border-border-subtle lg:block"
    >
      <ChatSidebar
        :username="auth.user?.username ?? ''"
        :role="userRole"
        :is-staff="auth.user?.is_staff ?? false"
        :busy="auth.busy"
        :error="logoutError"
        :conversations="conversations"
        :selected-conversation-id="selectedConversationId"
        @select-conversation="selectConversation"
        @new-chat="newChat"
        @logout="logout"
      />
    </aside>

    <dialog
      id="chat-menu"
      ref="mobileMenu"
      aria-label="Bočni meni"
      class="fixed inset-y-0 left-0 m-0 h-dvh max-h-none w-72 max-w-[85vw] border-0 bg-surface-subtle p-0 text-on-surface backdrop:bg-primary/30"
      @close="menuOpen = false"
      @click.self="closeMenu"
    >
      <ChatSidebar
        mobile
        :username="auth.user?.username ?? ''"
        :role="userRole"
        :is-staff="auth.user?.is_staff ?? false"
        :busy="auth.busy"
        :error="logoutError"
        :conversations="conversations"
        :selected-conversation-id="selectedConversationId"
        @select-conversation="selectConversation"
        @new-chat="newChat"
        @logout="logout"
        @close="closeMenu"
      />
    </dialog>

    <div class="flex min-w-0 flex-1 flex-col">
      <header class="flex min-h-20 items-center gap-3 border-b border-border-subtle px-4 sm:px-8">
        <button
          type="button"
          aria-label="Otvori meni"
          aria-controls="chat-menu"
          :aria-expanded="menuOpen"
          class="flex size-11 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover lg:hidden"
          @click="openMenu"
        >
          <AppIcon name="menu" class="size-5" />
        </button>
        <span class="truncate text-label-md text-secondary">{{
          currentConversation?.title || 'Novi razgovor'
        }}</span>
      </header>

      <main id="main" aria-label="Razgovor" class="flex flex-1 flex-col px-4 sm:px-8">
        <div
          class="mx-auto flex w-full max-w-reading flex-1 flex-col"
          :class="hasConversation ? '' : 'justify-center py-12 sm:py-20'"
        >
          <p v-if="loading" class="my-auto text-center text-body-md text-secondary" role="status">
            Učitavanje razgovora…
          </p>
          <div v-else-if="loadError && selectedConversationId" class="my-auto text-center">
            <p role="alert" class="text-body-md text-on-error-container">{{ loadError }}</p>
            <button
              type="button"
              class="mt-4 rounded-control border border-border-prominent px-4 py-2 text-label-md text-primary hover:bg-interactive-hover"
              @click="chat.loadConversation(selectedConversationId)"
            >
              Pokušaj ponovo
            </button>
          </div>
          <ChatThread
            v-else-if="currentConversation"
            :messages="currentConversation.messages"
            :username="auth.user?.username ?? ''"
          />
          <ChatWelcome v-else />
          <p
            v-if="sendError"
            role="alert"
            class="mb-3 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
          >
            {{ sendError }}
          </p>
          <div
            class="w-full"
            :class="hasConversation ? 'sticky bottom-0 mt-auto bg-background pt-4 pb-5' : ''"
          >
            <ChatComposer
              ref="composer"
              v-model="draft"
              v-model:source="source"
              :busy="sending"
              @submit="submitMessage"
            />
          </div>
          <div v-if="currentConversation" ref="chatEnd" aria-hidden="true" />
        </div>
      </main>
    </div>
  </div>
</template>
