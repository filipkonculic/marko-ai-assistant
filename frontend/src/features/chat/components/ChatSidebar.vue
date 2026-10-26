<script setup lang="ts">
import { nextTick, onMounted, onUnmounted, ref, useTemplateRef } from 'vue'
import AppButton from '../../../components/ui/AppButton.vue'
import AppDropdown from '../../../components/ui/AppDropdown.vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppLogo from '../../../components/ui/AppLogo.vue'
import {
  sidebarNavigationActiveItemClass,
  sidebarNavigationItemClass,
} from '../../../components/ui/sidebarNavigation'
import { adminHomeRouteName } from '../../admin/navigation'
import type { Conversation } from '../types'

const props = defineProps<{
  displayName: string
  username: string
  isStaff: boolean
  busy: boolean
  error: string
  mobile?: boolean
  conversations: Conversation[]
  selectedConversationId: number | null
}>()
const emit = defineEmits<{
  newChat: []
  selectConversation: [conversationId: number]
  renameConversation: [conversation: Conversation]
  deleteConversation: [conversation: Conversation]
  logout: []
  close: []
}>()

const activeActionsId = ref<number | null>(null)
const actionsPosition = ref({ top: 0, left: 0 })
const actionsMenu = useTemplateRef<HTMLDivElement>('actionsMenu')
let actionsTrigger: HTMLButtonElement | null = null

function closeActions() {
  activeActionsId.value = null
  actionsTrigger = null
}

async function openActions(conversationId: number, event: MouseEvent) {
  actionsTrigger = event.currentTarget as HTMLButtonElement
  activeActionsId.value = conversationId
  await nextTick()

  const menuRect = actionsMenu.value?.getBoundingClientRect()
  const menuWidth = menuRect?.width ?? 176
  const menuHeight = menuRect?.height ?? 96
  const viewportPadding = 8

  actionsPosition.value = {
    top: Math.min(window.innerHeight - menuHeight - viewportPadding, event.clientY),
    left: Math.min(window.innerWidth - menuWidth - viewportPadding, event.clientX),
  }
}

function handlePointerDown(event: PointerEvent) {
  if (
    activeActionsId.value !== null &&
    event.target instanceof Node &&
    !actionsMenu.value?.contains(event.target) &&
    !actionsTrigger?.contains(event.target)
  ) {
    closeActions()
  }
}

function handleKeyDown(event: KeyboardEvent) {
  if (event.key !== 'Escape' || activeActionsId.value === null) return
  const trigger = actionsTrigger
  closeActions()
  trigger?.focus()
}

function selectAction(action: 'rename' | 'delete') {
  const conversation = props.conversations.find((item) => item.id === activeActionsId.value)
  closeActions()
  if (!conversation) return
  if (action === 'rename') emit('renameConversation', conversation)
  else emit('deleteConversation', conversation)
}

onMounted(() => {
  document.addEventListener('pointerdown', handlePointerDown)
  document.addEventListener('keydown', handleKeyDown)
  window.addEventListener('resize', closeActions)
})

onUnmounted(() => {
  document.removeEventListener('pointerdown', handlePointerDown)
  document.removeEventListener('keydown', handleKeyDown)
  window.removeEventListener('resize', closeActions)
})
</script>

<template>
  <div class="flex h-full flex-col bg-surface-subtle p-4">
    <div class="mb-8 flex min-h-11 items-center gap-3">
      <button
        type="button"
        :disabled="busy"
        aria-label="Otvori novi razgovor"
        class="flex min-h-11 min-w-0 items-center gap-3 px-2 disabled:cursor-wait disabled:opacity-60"
        @click="$emit('newChat')"
      >
        <AppLogo class="size-7 shrink-0" />
        <span class="truncate text-headline-sm text-primary">Marko</span>
      </button>
      <button
        v-if="mobile"
        type="button"
        autofocus
        aria-label="Zatvori meni"
        class="ml-auto flex size-11 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
        @click="$emit('close')"
      >
        <AppIcon name="close" class="size-5" />
      </button>
    </div>

    <AppButton :disabled="busy" @click="$emit('newChat')">
      <AppIcon name="plus" class="size-5" />
      Novi razgovor
    </AppButton>

    <section aria-label="Istorija razgovora" class="mt-8 flex min-h-0 flex-1 flex-col">
      <h2 class="mb-3 px-3 text-label-md text-secondary">Vaši razgovori</h2>
      <div class="min-h-0 overflow-y-auto" @scroll="closeActions">
        <button
          v-for="conversation in conversations"
          :key="conversation.id"
          type="button"
          :disabled="busy"
          :aria-current="selectedConversationId === conversation.id ? 'page' : undefined"
          :class="[
            sidebarNavigationItemClass,
            selectedConversationId === conversation.id ? sidebarNavigationActiveItemClass : '',
          ]"
          class="disabled:cursor-wait disabled:opacity-60"
          @click="$emit('selectConversation', conversation.id)"
          @contextmenu.prevent="openActions(conversation.id, $event)"
        >
          <AppIcon name="chat" class="size-[18px] shrink-0" />
          <span class="truncate">{{ conversation.title || 'Novi razgovor' }}</span>
        </button>
      </div>
    </section>

    <Teleport to="body">
      <div
        v-if="activeActionsId !== null"
        ref="actionsMenu"
        role="menu"
        aria-label="Akcije razgovora"
        :style="{ top: `${actionsPosition.top}px`, left: `${actionsPosition.left}px` }"
        class="fixed z-50 w-44 rounded-card border border-border-subtle bg-surface p-1.5 shadow-paper"
      >
        <button
          type="button"
          role="menuitem"
          class="flex min-h-11 w-full items-center gap-3 rounded-control px-3 text-left text-body-md text-secondary hover:bg-interactive-hover hover:text-primary"
          @click="selectAction('rename')"
        >
          <AppIcon name="edit" class="size-[18px]" />
          Preimenuj
        </button>
        <button
          type="button"
          role="menuitem"
          class="flex min-h-11 w-full items-center gap-3 rounded-control px-3 text-left text-body-md text-error hover:bg-interactive-hover"
          @click="selectAction('delete')"
        >
          <AppIcon name="trash" class="size-[18px]" />
          Obriši
        </button>
      </div>
    </Teleport>

    <div class="mt-8 border-t border-border-subtle pt-4">
      <AppDropdown>
        <template #trigger>
          <span class="flex w-full items-center gap-3 p-2">
            <span
              class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface"
            >
              <AppIcon name="user" class="size-[18px] text-secondary" />
            </span>
            <span class="min-w-0 text-left">
              <span class="block truncate text-label-md text-primary" :title="displayName">
                {{ displayName }}
              </span>
              <span class="mt-0.5 block truncate text-code-sm text-secondary" :title="username">
                {{ username }}
              </span>
            </span>
            <AppIcon
              name="chevron-down"
              class="ml-auto size-4 shrink-0 rotate-180 transition-transform group-open:rotate-0"
            />
          </span>
        </template>
        <template #default>
          <RouterLink
            v-if="isStaff"
            :to="{ name: adminHomeRouteName }"
            class="flex min-h-11 w-full items-center gap-3 rounded-control px-3 text-label-md text-secondary hover:bg-interactive-hover hover:text-primary"
          >
            <AppIcon name="settings" class="size-[18px]" />
            Administracija
          </RouterLink>
          <button
            type="button"
            :disabled="busy"
            :aria-busy="busy"
            class="flex min-h-11 w-full items-center gap-3 rounded-control px-3 text-label-md text-secondary hover:bg-interactive-hover hover:text-primary disabled:cursor-wait disabled:opacity-60"
            @click="$emit('logout')"
          >
            <AppIcon name="logout" class="size-[18px]" />
            {{ busy ? 'Odjavljivanje…' : 'Odjavi se' }}
          </button>
        </template>
      </AppDropdown>
      <p
        v-if="error"
        role="alert"
        class="mt-3 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
      >
        {{ error }}
      </p>
    </div>
  </div>
</template>
