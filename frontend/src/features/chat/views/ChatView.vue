<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AppIcon from '../../../components/ui/AppIcon.vue'
import { useAuthStore } from '../../auth/stores/auth'
import { getUserRoleLabel } from '../../auth/user'
import { errorMessage } from '../../../services/http'
import ChatComposer from '../components/ChatComposer.vue'
import ChatSidebar from '../components/ChatSidebar.vue'
import ChatWelcome from '../components/ChatWelcome.vue'
import ChatThread from '../components/ChatThread.vue'
import { exampleConversation } from '../data/exampleConversation'
import type { ChatSource } from '../types'

const auth = useAuthStore()
const userRole = computed(() => getUserRoleLabel(auth.user))
const router = useRouter()
const route = useRoute()
const draft = ref('')
const exampleSelected = ref(route.query.new !== '1')
const source = ref<ChatSource>('documents')
const logoutError = ref('')
const composer = ref<InstanceType<typeof ChatComposer> | null>(null)
const mobileMenu = ref<HTMLDialogElement | null>(null)
const menuOpen = ref(false)
let desktop: MediaQueryList | undefined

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
  exampleSelected.value = false
  draft.value = ''
  source.value = 'documents'
  closeMenu()
  await nextTick()
  composer.value?.focus()
}

function selectExample() {
  exampleSelected.value = true
  closeMenu()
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
  desktop = window.matchMedia('(min-width: 1024px)')
  desktop.addEventListener('change', closeOnDesktop)
})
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
        :example-selected="exampleSelected"
        @select-example="selectExample"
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
        :example-selected="exampleSelected"
        @select-example="selectExample"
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
          exampleSelected ? exampleConversation.title : 'Novi razgovor'
        }}</span>
      </header>

      <main id="main" aria-label="Razgovor" class="flex flex-1 flex-col px-4 sm:px-8">
        <div
          class="mx-auto flex w-full max-w-reading flex-1 flex-col"
          :class="exampleSelected ? '' : 'justify-center py-12 sm:py-20'"
        >
          <ChatThread v-if="exampleSelected" />
          <ChatWelcome v-else />
          <div
            class="w-full"
            :class="exampleSelected ? 'sticky bottom-0 mt-auto bg-background pt-4 pb-5' : ''"
          >
            <ChatComposer ref="composer" v-model="draft" v-model:source="source" />
          </div>
        </div>
      </main>
    </div>
  </div>
</template>
