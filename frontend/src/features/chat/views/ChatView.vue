<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from '../../../components/ui/AppIcon.vue'
import { useAuthStore } from '../../auth/stores/auth'
import { getUserDisplayName } from '../../auth/user'
import { errorMessage } from '../../../services/http'
import { listFunctionalities } from '../services/chat'
import ChatComposer from '../components/ChatComposer.vue'
import ChatSidebar from '../components/ChatSidebar.vue'
import ChatWelcome from '../components/ChatWelcome.vue'
import ChatThread from '../components/ChatThread.vue'
import { useChatStore } from '../stores/chat'
import type { ChatFunctionality, ChatSource } from '../types'

const auth = useAuthStore()
const chat = useChatStore()
const { conversations, currentConversation, loading, sending, loadError, sendError } =
  storeToRefs(chat)
const userDisplayName = computed(() => getUserDisplayName(auth.user))
const username = computed(() => auth.user?.username ?? '')
const router = useRouter()
const route = useRoute()
const draft = ref('')
const source = ref<ChatSource>('')
const functionalities = ref<ChatFunctionality[]>([])
const functionalityError = ref('')
const logoutError = ref('')
const composer = ref<InstanceType<typeof ChatComposer> | null>(null)
const chatEnd = ref<HTMLDivElement | null>(null)
const mobileMenu = ref<HTMLDialogElement | null>(null)
const menuOpen = ref(false)
const showScrollToBottom = ref(false)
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

function updateScrollToBottom() {
  const root = document.documentElement
  const distanceFromBottom = root.scrollHeight - window.scrollY - window.innerHeight
  showScrollToBottom.value = hasConversation.value && distanceFromBottom > 240
}

function scrollToBottom() {
  chatEnd.value?.scrollIntoView({ behavior: 'smooth', block: 'end' })
}

async function newChat() {
  navigationVersion += 1
  chat.startNewConversation()
  draft.value = ''
  source.value = functionalities.value[0]?.code ?? ''
  closeMenu()
  await router.push({ name: 'chat' })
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
  if (!content || !source.value || sending.value) return
  draft.value = ''
  const wasNewConversation = selectedConversationId.value === null
  const submittedAtNavigationVersion = navigationVersion
  try {
    const conversationId = await chat.submitMessage(content, source.value)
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

async function loadFunctionalities() {
  functionalityError.value = ''
  try {
    functionalities.value = await listFunctionalities()
    if (!functionalities.value.some((item) => item.code === source.value)) {
      source.value = functionalities.value[0]?.code ?? ''
    }
  } catch (error) {
    functionalities.value = []
    source.value = ''
    functionalityError.value = errorMessage(error)
  }
}

onMounted(async () => {
  void chat.loadConversations()
  void loadFunctionalities()
  desktop = window.matchMedia('(min-width: 1024px)')
  desktop.addEventListener('change', closeOnDesktop)
  window.addEventListener('scroll', updateScrollToBottom, { passive: true })
  window.addEventListener('resize', updateScrollToBottom)
  updateScrollToBottom()
  if (selectedConversationId.value === null) {
    await nextTick()
    composer.value?.focus()
  }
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
    updateScrollToBottom()
  },
)
onUnmounted(() => {
  desktop?.removeEventListener('change', closeOnDesktop)
  window.removeEventListener('scroll', updateScrollToBottom)
  window.removeEventListener('resize', updateScrollToBottom)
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
      class="sticky top-0 hidden h-dvh w-64 shrink-0 overflow-hidden border-r border-border-subtle lg:block"
    >
      <ChatSidebar
        :display-name="userDisplayName"
        :username="username"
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
        :display-name="userDisplayName"
        :username="username"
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
            :participant-name="userDisplayName"
          />
          <ChatWelcome v-else />
          <p
            v-if="sendError"
            role="alert"
            class="mb-3 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
          >
            {{ sendError }}
          </p>
          <p
            v-if="functionalityError"
            role="alert"
            class="mb-3 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
          >
            {{ functionalityError }}
          </p>
          <button
            v-if="showScrollToBottom"
            type="button"
            aria-label="Idi na kraj razgovora"
            title="Idi na kraj razgovora"
            class="fixed bottom-35 left-1/2 z-20 flex size-11 -translate-x-1/2 items-center justify-center rounded-full border border-border-prominent bg-surface text-secondary shadow-paper hover:bg-surface-subtle hover: lg:ml-32"
            @click="scrollToBottom"
          >
            <AppIcon name="chevron-down" class="size-5" />
          </button>
          <div
            class="w-full"
            :class="hasConversation ? 'sticky bottom-0 mt-auto bg-background pt-4 pb-5' : ''"
          >
            <ChatComposer
              ref="composer"
              v-model="draft"
              v-model:source="source"
              :busy="sending"
              :functionalities="functionalities"
              @submit="submitMessage"
            />
          </div>
          <div v-if="currentConversation" ref="chatEnd" aria-hidden="true" />
        </div>
      </main>
    </div>
  </div>
</template>
