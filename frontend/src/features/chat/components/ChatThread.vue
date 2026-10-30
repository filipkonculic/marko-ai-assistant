<script setup lang="ts">
import { onUnmounted, ref } from 'vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppLogo from '../../../components/ui/AppLogo.vue'
import { sourceContent } from '../../../utils/sourceText'
import CalendarProposalCard from '../../calendar/components/CalendarProposalCard.vue'
import { calendarProposalText } from '../../calendar/calendarProposal'
import type { CalendarEventProposalPayload } from '../../calendar/types'
import type { Message, MessageRating } from '../types'

withDefaults(
  defineProps<{
    messages: Message[]
    participantName: string
    interactive?: boolean
    calendarProposalBusyIds?: number[]
    calendarProposalErrors?: Record<number, string>
  }>(),
  { interactive: true, calendarProposalBusyIds: () => [], calendarProposalErrors: () => ({}) },
)
defineEmits<{
  rateMessage: [messageId: number, rating: MessageRating]
  confirmCalendarProposal: [proposalId: number, payload: CalendarEventProposalPayload]
  cancelCalendarProposal: [proposalId: number]
}>()

type CopyAction = 'answer' | 'sources'
const copiedActions = ref<Record<number, CopyAction | undefined>>({})
const copyFeedbackTimers = new Map<number, ReturnType<typeof setTimeout>>()

function copySelectedText(event: ClipboardEvent) {
  const selection = window.getSelection()
  if (!selection || selection.isCollapsed || !event.clipboardData) return

  const text = selection.toString().replace(/(?:[\t ]*\r?\n)+$/, '')
  event.preventDefault()
  event.clipboardData.setData('text/plain', text)
}

async function writeToClipboard(text: string) {
  if (navigator.clipboard?.writeText) {
    await navigator.clipboard.writeText(text)
    return
  }

  const textarea = document.createElement('textarea')
  textarea.value = text
  textarea.style.position = 'fixed'
  textarea.style.opacity = '0'
  document.body.append(textarea)
  textarea.select()
  const copied = document.execCommand('copy')
  textarea.remove()
  if (!copied) throw new Error('Kopiranje nije podržano.')
}

function messageText(message: Message) {
  return message.calendar_proposal
    ? calendarProposalText(message.calendar_proposal)
    : message.content
}

function hasPendingCalendarProposal(message: Message) {
  return (
    message.calendar_proposal?.status === 'draft' ||
    message.calendar_proposal?.status === 'submitting'
  )
}

function messageWithSources(message: Message) {
  const content = messageText(message)
  if (!message.sources.length) return content

  const sources = message.sources
    .map((source) => {
      const heading = `${source.position + 1}. ${source.document_title}`
      const section = source.section_title || source.original_filename
      return `${heading}\n${section}\n${sourceContent(source.text)}`
    })
    .join('\n\n')

  return `${content}\n\nIzvori:\n${sources}`
}

async function copyMessage(message: Message, action: CopyAction) {
  const content = action === 'sources' ? messageWithSources(message) : messageText(message)

  try {
    await writeToClipboard(content)
    copiedActions.value[message.id] = action
    const existingTimer = copyFeedbackTimers.get(message.id)
    if (existingTimer) clearTimeout(existingTimer)
    copyFeedbackTimers.set(
      message.id,
      setTimeout(() => {
        copiedActions.value[message.id] = undefined
        copyFeedbackTimers.delete(message.id)
      }, 1800),
    )
  } catch {
    copiedActions.value[message.id] = undefined
  }
}

onUnmounted(() => {
  copyFeedbackTimers.forEach(clearTimeout)
  copyFeedbackTimers.clear()
})
</script>

<template>
  <section class="py-8 sm:py-10" @copy="copySelectedText">
    <ol aria-label="Poruke u razgovoru" class="space-y-8">
      <li v-for="message in messages" :key="message.id">
        <article
          v-if="message.role === 'user'"
          class="ml-auto max-w-[85%] rounded-2xl bg-surface-subtle px-5 py-4"
        >
          <h2 class="mb-2 text-label-md text-secondary">{{ participantName }}</h2>
          <p class="whitespace-pre-line text-body-md text-primary">{{ message.content }}</p>
        </article>
        <article v-else-if="message.status !== 'failed'" class="flex items-start gap-3 sm:gap-4">
          <AppLogo variant="headset" class="mt-0.5 size-7 shrink-0" />
          <div class="min-w-0 flex-1">
            <h2 class="mb-2 text-label-md text-primary">Marko</h2>
            <p
              v-if="message.status === 'pending'"
              class="text-body-md text-secondary"
              role="status"
            >
              <span>Pripremam odgovor</span>
              <span class="pending-dots" aria-hidden="true">
                <span>.</span><span>.</span><span>.</span>
              </span>
            </p>
            <p
              v-else-if="message.content"
              class="whitespace-pre-line text-body-md leading-7 text-primary"
            >
              {{ message.content }}
            </p>

            <CalendarProposalCard
              v-if="message.calendar_proposal"
              :proposal="message.calendar_proposal"
              :interactive="interactive"
              :busy="calendarProposalBusyIds.includes(message.calendar_proposal.id)"
              :error="calendarProposalErrors[message.calendar_proposal.id]"
              @confirm="
                (proposalId, payload) => $emit('confirmCalendarProposal', proposalId, payload)
              "
              @cancel="(proposalId) => $emit('cancelCalendarProposal', proposalId)"
            />

            <details
              v-if="message.sources.length"
              class="mt-5 rounded-card border border-border-subtle bg-surface-subtle"
            >
              <summary class="cursor-pointer px-4 py-3 text-label-md text-secondary">
                Izvori ({{ message.sources.length }})
              </summary>
              <ol class="space-y-3 border-t border-border-subtle px-4 py-3">
                <li v-for="source in message.sources" :key="source.chunk_id">
                  <p class="text-label-md text-primary">
                    {{ source.position + 1 }}. {{ source.document_title }}
                  </p>
                  <p class="mt-0.5 text-code-sm text-secondary">
                    {{ source.section_title || source.original_filename }}
                  </p>
                  <p class="mt-2 whitespace-pre-line text-body-md text-secondary">
                    {{ sourceContent(source.text) }}
                  </p>
                </li>
              </ol>
            </details>

            <div
              v-if="
                message.role === 'assistant' &&
                message.status === 'completed' &&
                !hasPendingCalendarProposal(message)
              "
              class="mt-4 flex flex-wrap items-center gap-1 text-code-sm text-secondary"
              aria-label="Akcije za odgovor"
            >
              <button
                type="button"
                :aria-label="
                  copiedActions[message.id] === 'answer' ? 'Kopirano' : 'Kopiraj odgovor'
                "
                :title="copiedActions[message.id] === 'answer' ? 'Kopirano' : 'Kopiraj odgovor'"
                :class="
                  copiedActions[message.id] === 'answer'
                    ? 'bg-surface-subtle text-primary'
                    : 'hover:bg-interactive-hover hover:text-primary'
                "
                class="order-1 inline-flex min-h-9 items-center gap-2 rounded-control px-3"
                @click="copyMessage(message, 'answer')"
              >
                <AppIcon
                  :name="copiedActions[message.id] === 'answer' ? 'check' : 'copy'"
                  class="size-4"
                />
              </button>
              <button
                v-if="message.sources.length"
                type="button"
                :aria-label="
                  copiedActions[message.id] === 'sources'
                    ? 'Kopirano s izvorima'
                    : 'Kopiraj odgovor s izvorima'
                "
                :title="
                  copiedActions[message.id] === 'sources'
                    ? 'Kopirano s izvorima'
                    : 'Kopiraj odgovor s izvorima'
                "
                :class="
                  copiedActions[message.id] === 'sources'
                    ? 'bg-surface-subtle text-primary'
                    : 'hover:bg-interactive-hover hover:text-primary'
                "
                class="order-2 inline-flex min-h-9 items-center gap-2 rounded-control px-3"
                @click="copyMessage(message, 'sources')"
              >
                <AppIcon
                  :name="copiedActions[message.id] === 'sources' ? 'check' : 'copy-sources'"
                  class="size-4"
                />
              </button>
              <button
                type="button"
                :disabled="!interactive"
                aria-label="Sviđa mi se odgovor"
                title="Sviđa mi se odgovor"
                :aria-pressed="message.rating === 'like'"
                :class="
                  message.rating === 'like'
                    ? 'bg-emerald-50 text-emerald-700'
                    : interactive
                      ? 'hover:bg-interactive-hover hover:text-primary'
                      : ''
                "
                class="order-3 inline-flex size-9 items-center justify-center rounded-control disabled:cursor-default"
                @click="$emit('rateMessage', message.id, 'like')"
              >
                <AppIcon name="thumb-up" class="size-[18px]" />
              </button>
              <button
                type="button"
                :disabled="!interactive"
                aria-label="Ne sviđa mi se odgovor"
                title="Ne sviđa mi se odgovor"
                :aria-pressed="message.rating === 'dislike'"
                :class="
                  message.rating === 'dislike'
                    ? 'bg-error-container text-error'
                    : interactive
                      ? 'hover:bg-interactive-hover hover:text-primary'
                      : ''
                "
                class="order-4 inline-flex size-9 items-center justify-center rounded-control disabled:cursor-default"
                @click="$emit('rateMessage', message.id, 'dislike')"
              >
                <AppIcon name="thumb-down" class="size-[18px]" />
              </button>
            </div>
          </div>
        </article>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.pending-dots {
  display: inline-flex;
  margin-left: 0.05rem;
  font-weight: 600;
}

.pending-dots span {
  opacity: 0.5;
  animation: pending-dot 1.2s ease-in-out infinite;
}

.pending-dots span:nth-child(2) {
  animation-delay: 0.16s;
}

.pending-dots span:nth-child(3) {
  animation-delay: 0.32s;
}

@keyframes pending-dot {
  0%,
  60%,
  100% {
    opacity: 0.5;
  }

  30% {
    opacity: 1;
  }
}

@media (prefers-reduced-motion: reduce) {
  .pending-dots span {
    animation: none;
    opacity: 1;
  }
}
</style>
