<script setup lang="ts">
import { computed, ref } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import type { ConfigurationRevision, RevisionImpact } from '../types'

const props = defineProps<{
  revision: ConfigurationRevision | null
  impact: RevisionImpact | null
  activating: boolean
  error: string
  usesKnowledgeBase: boolean
}>()

const emit = defineEmits<{ activate: [] }>()
const dialog = ref<HTMLDialogElement | null>(null)
const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})
const reindexReasons = computed(() => {
  if (!props.impact?.requires_reindex) return []

  const fieldReasons: Record<string, string> = {
    embedding_model: 'Promijenjen je model za embedding.',
    chunk_size: 'Promijenjena je veličina segmenata dokumenta.',
    vector_store_implementation: 'Promijenjena je implementacija vektorske baze.',
  }
  const reasons = props.impact.index_relevant_changes
    .map((field) => fieldReasons[field])
    .filter((reason): reason is string => Boolean(reason))

  if (
    props.impact.knowledge_bases.some((knowledgeBase) => knowledgeBase.active_index_id === null)
  ) {
    reasons.push('Baza znanja još nema aktivan indeks.')
  }
  return reasons
})

function showModal() {
  dialog.value?.showModal()
}

function close() {
  dialog.value?.close()
}

defineExpose({ showModal, close })
</script>

<template>
  <dialog
    ref="dialog"
    aria-labelledby="revision-activation-title"
    class="m-auto w-[calc(100%-2rem)] max-w-md rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
    @click.self="close"
  >
    <div v-if="revision" class="p-6 sm:p-7">
      <div class="flex items-start justify-between gap-4">
        <h2 id="revision-activation-title" class="mt-2 text-headline-sm text-primary">
          Aktiviraj reviziju?
        </h2>
        <button
          type="button"
          aria-label="Zatvori"
          class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
          @click="close"
        >
          <AppIcon name="close" class="size-5" />
        </button>
      </div>
      <p class="mt-3 text-body-md text-secondary">
        <template v-if="impact?.requires_reindex">
          Aktiviranje će postaviti ovaj profil kao aktivnu konfiguraciju i ponovo izgraditi bazu
          znanja.
        </template>
        <template v-else-if="usesKnowledgeBase">
          Aktiviranje će postaviti ovaj profil kao aktivnu konfiguraciju. Ponovna izgradnja baze
          znanja nije potrebna.
        </template>
        <template v-else>
          Aktiviranje će postaviti ovaj profil kao aktivnu konfiguraciju.
        </template>
      </p>
      <div v-if="reindexReasons.length" class="mt-3 text-body-md text-secondary">
        <p class="text-error">Ponovna izgradnja je potrebna jer:</p>
        <ul class="mt-2 list-disc space-y-1 pl-5">
          <li v-for="reason in reindexReasons" :key="reason">{{ reason }}</li>
        </ul>
      </div>
      <p class="mt-3 break-words text-body-md text-secondary">
        <strong class="text-primary">
          Revizija {{ revision.version }},
          {{ dateFormatter.format(new Date(revision.created_at)) }}
        </strong>
      </p>
      <p v-if="error" role="alert" class="mt-4 text-body-md text-error">{{ error }}</p>
      <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          :disabled="activating"
          class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover"
          @click="close"
        >
          Otkaži
        </button>
        <button
          type="button"
          :disabled="activating"
          class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          @click="emit('activate')"
        >
          <span
            v-if="activating"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ activating ? 'Aktiviranje…' : 'Aktiviraj reviziju' }}
        </button>
      </div>
    </div>
  </dialog>
</template>
