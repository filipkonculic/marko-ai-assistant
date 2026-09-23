<script setup lang="ts">
import { onUnmounted, ref } from 'vue'
import AppIcon from '../../../components/ui/AppIcon.vue'
import AppLogo from '../../../components/ui/AppLogo.vue'
import type { Message, MessageSource } from '../types'

defineProps<{ messages: Message[]; username: string }>()

type Rating = 'like' | 'dislike'
type CopyAction = 'answer' | 'sources'
const ratings = ref<Record<number, Rating | undefined>>({})
const copiedActions = ref<Record<number, CopyAction | undefined>>({})
const copyFeedbackTimers = new Map<number, ReturnType<typeof setTimeout>>()

function toggleRating(messageId: number, rating: Rating) {
  ratings.value[messageId] = ratings.value[messageId] === rating ? undefined : rating
}

function sourceContent(source: MessageSource) {
  const lines = source.text.split(/\r?\n/)
  if (lines[0]?.startsWith('Document: ') && lines[1]?.startsWith('Section: ')) {
    return lines.slice(2).join('\n').trimStart()
  }
  return source.text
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

function messageWithSources(message: Message) {
  if (!message.sources.length) return message.content

  const sources = message.sources
    .map((source) => {
      const heading = `${source.position + 1}. ${source.document_title}`
      const section = source.section_title || source.original_filename
      return `${heading}\n${section}\n${sourceContent(source)}`
    })
    .join('\n\n')

  return `${message.content}\n\nIzvori:\n${sources}`
}

async function copyMessage(message: Message, action: CopyAction) {
  const content = action === 'sources' ? messageWithSources(message) : message.content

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
  <section class="py-8 sm:py-10">
    <ol aria-label="Poruke u razgovoru" class="space-y-8">
      <li v-for="message in messages" :key="message.id">
        <article
          v-if="message.role === 'user'"
          class="ml-auto max-w-[85%] rounded-2xl bg-surface-subtle px-5 py-4"
        >
          <h2 class="mb-2 text-label-md text-secondary">{{ username }}</h2>
          <p class="whitespace-pre-line text-body-md text-primary">{{ message.content }}</p>
        </article>
        <article v-else class="flex items-start gap-3 sm:gap-4">
          <AppLogo variant="headset" class="mt-0.5 size-7 shrink-0" />
          <div class="min-w-0 flex-1">
            <h2 class="mb-2 text-label-md text-primary">Dane</h2>
            <p
              v-if="message.status === 'pending'"
              class="text-body-md text-secondary"
              role="status"
            >
              <span class="pending-answer">Pripremam odgovor…</span>
            </p>
            <p
              v-else-if="message.status === 'failed'"
              class="rounded-control bg-error-container p-3 text-body-md text-on-error-container"
              role="alert"
            >
              Odgovor nije mogao biti pripremljen. Pokušajte ponovo.
            </p>
            <p v-else class="whitespace-pre-line text-body-md leading-7 text-primary">
              {{ message.content }}
            </p>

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
                    {{ sourceContent(source) }}
                  </p>
                </li>
              </ol>
            </details>

            <div
              v-if="message.role === 'assistant' && message.status === 'completed'"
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
                class="inline-flex min-h-9 items-center gap-2 rounded-control px-3"
                @click="copyMessage(message, 'answer')"
              >
                <AppIcon
                  :name="copiedActions[message.id] === 'answer' ? 'check' : 'copy'"
                  class="size-4"
                />
              </button>
              <button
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
                class="inline-flex min-h-9 items-center gap-2 rounded-control px-3"
                @click="copyMessage(message, 'sources')"
              >
                <AppIcon
                  :name="copiedActions[message.id] === 'sources' ? 'check' : 'copy-sources'"
                  class="size-4"
                />
              </button>
              <button
                type="button"
                aria-label="Sviđa mi se odgovor"
                title="Sviđa mi se odgovor"
                :aria-pressed="ratings[message.id] === 'like'"
                :class="
                  ratings[message.id] === 'like'
                    ? 'bg-emerald-50 text-emerald-700'
                    : 'hover:bg-interactive-hover hover:text-primary'
                "
                class="inline-flex size-9 items-center justify-center rounded-control"
                @click="toggleRating(message.id, 'like')"
              >
                <AppIcon name="thumb-up" class="size-[18px]" />
              </button>
              <button
                type="button"
                aria-label="Ne sviđa mi se odgovor"
                title="Ne sviđa mi se odgovor"
                :aria-pressed="ratings[message.id] === 'dislike'"
                :class="
                  ratings[message.id] === 'dislike'
                    ? 'bg-error-container text-error'
                    : 'hover:bg-interactive-hover hover:text-primary'
                "
                class="inline-flex size-9 items-center justify-center rounded-control"
                @click="toggleRating(message.id, 'dislike')"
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
.pending-answer {
  background: linear-gradient(
    90deg,
    var(--color-secondary) 0%,
    var(--color-secondary) 38%,
    var(--color-primary) 50%,
    var(--color-secondary) 62%,
    var(--color-secondary) 100%
  );
  background-size: 250% 100%;
  background-clip: text;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  color: transparent;
  animation: answer-shimmer 2s linear infinite;
  will-change: background-position;
}

@keyframes answer-shimmer {
  from {
    background-position: 150% 0;
  }
  to {
    background-position: -150% 0;
  }
}
</style>
