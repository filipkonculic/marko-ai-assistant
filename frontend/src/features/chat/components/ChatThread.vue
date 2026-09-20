<script setup lang="ts">
import AppLogo from '../../../components/ui/AppLogo.vue'
import type { Message, MessageSource } from '../types'

defineProps<{ messages: Message[]; username: string }>()

function sourceContent(source: MessageSource) {
  const lines = source.text.split(/\r?\n/)
  if (lines[0]?.startsWith('Document: ') && lines[1]?.startsWith('Section: ')) {
    return lines.slice(2).join('\n').trimStart()
  }
  return source.text
}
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
