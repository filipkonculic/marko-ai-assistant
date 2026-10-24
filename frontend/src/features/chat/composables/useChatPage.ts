import { storeToRefs } from 'pinia'
import { computed, nextTick, onMounted, onUnmounted, ref, useTemplateRef, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorMessage } from '../../../services/http'
import { useAuthStore } from '../../auth/stores/auth'
import { getUserDisplayName } from '../../auth/user'
import ChatComposer from '../components/ChatComposer.vue'
import { listFunctionalities } from '../services/chat'
import { useChatStore } from '../stores/chat'
import type { ChatFunctionality, ChatSource } from '../types'

export function useChatPage() {
  const auth = useAuthStore()
  const chat = useChatStore()
  const {
    conversations,
    currentConversation,
    loading,
    sending,
    loadError,
    sendError,
    ratingError,
  } = storeToRefs(chat)
  const router = useRouter()
  const route = useRoute()
  const draft = ref('')
  const source = ref<ChatSource>('')
  const functionalities = ref<ChatFunctionality[]>([])
  const functionalityError = ref('')
  const logoutError = ref('')
  const composer = useTemplateRef<InstanceType<typeof ChatComposer>>('composer')
  const chatEnd = useTemplateRef<HTMLDivElement>('chatEnd')
  const mobileMenu = useTemplateRef<HTMLDialogElement>('mobileMenu')
  const menuOpen = ref(false)
  const showScrollToBottom = ref(false)
  let desktop: MediaQueryList | undefined
  let navigationVersion = 0

  const userDisplayName = computed(() => getUserDisplayName(auth.user))
  const username = computed(() => auth.user?.username ?? '')
  const selectedConversationId = computed(() => {
    const value = Number(route.params.conversationId)
    return Number.isInteger(value) && value > 0 ? value : null
  })
  const hasConversation = computed(() => currentConversation.value !== null)
  const pageTitle = computed(() => {
    if (selectedConversationId.value === null) return 'Novi razgovor'
    if (currentConversation.value?.id === selectedConversationId.value) {
      return currentConversation.value.title || 'Novi razgovor'
    }
    return (
      conversations.value.find((conversation) => conversation.id === selectedConversationId.value)
        ?.title || 'Razgovor'
    )
  })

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
  watch(pageTitle, (title) => (document.title = title), { immediate: true })
  watch(
    () => currentConversation.value?.id ?? null,
    async () => {
      showScrollToBottom.value = false
      await nextTick()
      updateScrollToBottom()
    },
  )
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

  return {
    auth,
    chat,
    conversations,
    currentConversation,
    loading,
    sending,
    loadError,
    sendError,
    ratingError,
    userDisplayName,
    username,
    draft,
    source,
    functionalities,
    functionalityError,
    logoutError,
    menuOpen,
    showScrollToBottom,
    selectedConversationId,
    hasConversation,
    openMenu,
    closeMenu,
    newChat,
    selectConversation,
    submitMessage,
    logout,
    scrollToBottom,
  }
}
