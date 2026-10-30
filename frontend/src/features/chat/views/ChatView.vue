<script setup lang="ts">
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppInput from '../../../components/ui/AppInput.vue'
import AppDeleteDialog from '../../../components/ui/AppDeleteDialog.vue'
import ChatComposer from '../components/ChatComposer.vue'
import ChatSidebar from '../components/ChatSidebar.vue'
import ChatThread from '../components/ChatThread.vue'
import ChatWelcome from '../components/ChatWelcome.vue'
import { useChatPage } from '../composables/useChatPage'

const {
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
  actionConversation,
  renameTitle,
  conversationActionBusy,
  conversationActionError,
  showScrollToBottom,
  selectedConversationId,
  hasConversation,
  canInteract,
  participantName,
  openMenu,
  closeMenu,
  openRenameDialog,
  openDeleteDialog,
  closeRenameDialog,
  closeDeleteDialog,
  handleConversationDialogCancel,
  renameConversation,
  deleteConversation,
  newChat,
  selectConversation,
  submitMessage,
  logout,
  scrollToBottom,
} = useChatPage()
</script>

<template>
  <div class="flex min-h-dvh">
    <a
      href="#chat-question"
      class="sr-only z-50 rounded-control bg-surface p-3 text-label-md focus:not-sr-only focus:fixed focus:top-4 focus:left-4"
    >
      Pređi na upit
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
        @rename-conversation="openRenameDialog"
        @delete-conversation="openDeleteDialog"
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
        @rename-conversation="openRenameDialog"
        @delete-conversation="openDeleteDialog"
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
        <span
          v-if="currentConversation && !currentConversation.is_active"
          role="img"
          aria-label="Arhivirano"
          title="Arhivirano"
          class="inline-flex shrink-0 text-secondary"
        >
          <AppIcon name="archive" class="size-4" />
        </span>
        <span class="truncate text-label-md text-secondary">
          {{ currentConversation?.title || 'Novi razgovor' }}
        </span>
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
            :participant-name="participantName"
            :interactive="canInteract"
            :calendar-proposal-busy-ids="chat.calendarProposalBusyIds"
            :calendar-proposal-errors="chat.calendarProposalErrors"
            @rate-message="chat.toggleMessageRating"
            @confirm-calendar-proposal="chat.confirmCalendarProposal"
            @cancel-calendar-proposal="chat.cancelCalendarProposal"
          />
          <ChatWelcome v-else />
          <p
            v-if="sendError && canInteract"
            role="alert"
            class="mb-3 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
          >
            {{ sendError }}
          </p>
          <p
            v-if="ratingError && canInteract"
            role="alert"
            class="mb-3 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
          >
            {{ ratingError }}
          </p>
          <p
            v-if="functionalityError && canInteract"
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
            v-if="canInteract"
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

    <dialog
      ref="renameDialog"
      aria-labelledby="rename-conversation-title"
      class="m-auto w-[calc(100%-2rem)] max-w-md rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
      @click.self="closeRenameDialog"
      @cancel="handleConversationDialogCancel"
    >
      <form class="p-6 sm:p-7" @submit.prevent="renameConversation">
        <div class="flex items-start justify-between gap-4">
          <h2 id="rename-conversation-title" class="mt-2 text-headline-sm text-primary">
            Preimenuj razgovor
          </h2>
          <button
            type="button"
            aria-label="Zatvori"
            :disabled="conversationActionBusy"
            class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover disabled:cursor-wait disabled:opacity-50"
            @click="closeRenameDialog"
          >
            <AppIcon name="close" class="size-5" />
          </button>
        </div>
        <div class="mt-3">
          <AppInput
            id="conversation-title"
            v-model="renameTitle"
            label="Naziv razgovora"
            maxlength="255"
            required
            :disabled="conversationActionBusy"
          />
        </div>
        <p v-if="conversationActionError" role="alert" class="mt-4 text-body-md text-error">
          {{ conversationActionError }}
        </p>
        <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            type="button"
            :disabled="conversationActionBusy"
            class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:cursor-wait disabled:opacity-50"
            @click="closeRenameDialog"
          >
            Otkaži
          </button>
          <button
            type="submit"
            :disabled="conversationActionBusy || !renameTitle.trim()"
            class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          >
            <span
              v-if="conversationActionBusy"
              class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
            />
            {{ conversationActionBusy ? 'Čuvanje…' : 'Sačuvaj' }}
          </button>
        </div>
      </form>
    </dialog>

    <AppDeleteDialog
      id="delete-conversation"
      ref="deleteDialog"
      title="Obriši razgovor?"
      description="Razgovor će biti obrisan."
      :subject="actionConversation?.title || 'Novi razgovor'"
      :busy="conversationActionBusy"
      :error="conversationActionError"
      @close="closeDeleteDialog"
      @confirm="deleteConversation"
    />
  </div>
</template>
