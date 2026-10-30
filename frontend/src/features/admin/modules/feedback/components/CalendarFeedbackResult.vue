<script setup lang="ts">
import { computed, useTemplateRef } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import CalendarProposalCard from '../../../../calendar/components/CalendarProposalCard.vue'
import { formatDuration } from '../formatters'
import type { FeedbackCalendarProposal } from '../types'

const props = defineProps<{
  proposal: FeedbackCalendarProposal
  durationMs: number | null
}>()

const eventDialog = useTemplateRef<HTMLDialogElement>('eventDialog')

type JsonTokenKind = 'plain' | 'key' | 'value'

interface JsonToken {
  text: string
  kind: JsonTokenKind
}

const modelJsonTokens = computed<JsonToken[]>(() => {
  const json = JSON.stringify(props.proposal.initial_values, null, 2) ?? 'null'
  const pattern =
    /"(?:\\u[a-fA-F0-9]{4}|\\[^u]|[^\\"])*"\s*:|"(?:\\u[a-fA-F0-9]{4}|\\[^u]|[^\\"])*"|\b(?:true|false|null)\b|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g

  const tokens: JsonToken[] = []
  let position = 0

  for (const match of json.matchAll(pattern)) {
    const index = match.index ?? 0

    if (index > position) {
      tokens.push({
        text: json.slice(position, index),
        kind: 'plain',
      })
    }

    const text = match[0]
    const kind: JsonTokenKind =
      text.startsWith('"') && text.trimEnd().endsWith(':') ? 'key' : 'value'

    tokens.push({ text, kind })
    position = index + text.length
  }

  if (position < json.length) {
    tokens.push({
      text: json.slice(position),
      kind: 'plain',
    })
  }

  return tokens
})

const statusLabel = computed(() => {
  if (props.proposal.status === 'created') return 'Događaj kreiran'
  if (props.proposal.status === 'failed') return 'Kreiranje nije uspjelo'
  if (props.proposal.status === 'cancelled') return 'Prijedlog otkazan'
  if (props.proposal.status === 'submitting') return 'Kreiranje u toku'
  return 'U pripremi'
})

const statusClass = computed(() => {
  if (props.proposal.status === 'created') return 'bg-emerald-50 text-emerald-700'
  if (props.proposal.status === 'failed') return 'bg-error-container text-on-error-container'
  return 'bg-surface-subtle text-secondary'
})

const approvedAt = computed(() => {
  if (!props.proposal.approved_at) return 'Nije zabilježeno'

  return new Intl.DateTimeFormat('sr-Latn-BA', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(props.proposal.approved_at))
})

function openEventDialog() {
  eventDialog.value?.showModal()
}

function closeEventDialog() {
  eventDialog.value?.close()
}
</script>

<template>
  <section aria-label="Calendar rezultat">
    <div class="flex min-h-10 flex-wrap items-center justify-between gap-4">
      <button
        v-if="proposal.status === 'created'"
        type="button"
        class="inline-flex min-h-10 items-center gap-2 text-label-md text-secondary hover:text-primary"
        @click="openEventDialog"
      >
        Prikaži događaj
      </button>

      <span
        :class="statusClass"
        class="ml-auto inline-flex min-h-7 items-center rounded-full px-3 text-code-sm"
      >
        {{ statusLabel }}
      </span>
    </div>

    <article
      aria-labelledby="model-answer-title"
      class="mt-4 rounded-card border border-border-subtle bg-surface p-6 shadow-paper sm:p-7"
    >
      <div class="flex h-8 items-center justify-between gap-3">
        <h2 id="model-answer-title" class="text-headline-sm text-primary">Odgovor modela</h2>
      </div>

      <pre
        class="json-code mt-5 max-h-96 overflow-auto rounded-control p-5 text-code-sm whitespace-pre"
      ><code><span
        v-for="(token, index) in modelJsonTokens"
        :key="index"
        :class="`json-${token.kind}`"
      >{{ token.text }}</span></code></pre>

      <p class="mt-5 text-right text-code-sm text-secondary">
        {{ formatDuration(durationMs) }}
      </p>
    </article>

    <dialog
      ref="eventDialog"
      aria-label="Kreirani događaj"
      class="m-auto w-[calc(100%-2rem)] max-w-2xl rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
      @click.self="closeEventDialog"
    >
      <div class="px-6 pt-2 pb-6 sm:px-8 sm:pt-3 sm:pb-8">
        <div class="flex justify-end">
          <button
            type="button"
            aria-label="Zatvori"
            class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
            @click="closeEventDialog"
          >
            <AppIcon name="close" class="size-5" />
          </button>
        </div>

        <CalendarProposalCard class="mt-0" :proposal="proposal" :interactive="false" />

        <dl
          class="mt-5 grid gap-5 rounded-card border border-border-subtle bg-surface-subtle p-5 text-body-md sm:grid-cols-2"
        >
          <div>
            <dt class="text-code-sm text-secondary">Kalendar</dt>
            <dd class="mt-1 text-primary">
              {{ proposal.destination_calendar_display_name || 'Nije zabilježen' }}
            </dd>
          </div>

          <div>
            <dt class="text-code-sm text-secondary">Kreirano</dt>
            <dd class="mt-1 text-primary">
              {{ approvedAt }}
            </dd>
          </div>
        </dl>
      </div>
    </dialog>
  </section>
</template>

<style scoped>
.json-code {
  color: #a8a49b;
  background-color: #292824;
  border: 1px solid #45433d;
  line-height: 1.75;
  tab-size: 2;
}

.json-code .json-key {
  color: #e2d3b5;
}

.json-code .json-value {
  color: #91ceb0;
}
</style>
