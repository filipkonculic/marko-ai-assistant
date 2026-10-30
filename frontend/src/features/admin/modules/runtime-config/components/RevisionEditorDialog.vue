<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import type {
  ConfigurationRevision,
  LlmEndpoint,
  ModelCatalogEntry,
  RevisionPayload,
} from '../types'
import RevisionForm from './RevisionForm.vue'

defineProps<{
  revision: ConfigurationRevision | null
  modelValue: RevisionPayload | null
  endpoints: LlmEndpoint[]
  embeddingModels: ModelCatalogEntry[]
  rerankerModels: ModelCatalogEntry[]
  llmModels: string[]
  usesKnowledgeBase: boolean
  editable: boolean
  saving: boolean
  error: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: RevisionPayload | null]
  save: []
  endpointChange: [id: number]
}>()

const dialog = ref<HTMLDialogElement | null>(null)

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
    aria-labelledby="revision-editor-title"
    class="m-auto max-h-[92dvh] w-[calc(100%-2rem)] max-w-5xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
    @click.self="close"
  >
    <form v-if="modelValue" class="p-6 sm:p-8" @submit.prevent="emit('save')">
      <div class="flex items-start justify-between gap-4">
        <div>
          <h2 id="revision-editor-title" class="font-editorial text-headline-lg text-primary">
            {{ editable ? 'Uredi nacrt' : `Pregled revizije ${revision?.version}` }}
          </h2>
          <p class="mt-2 text-body-md text-secondary">
            {{
              editable
                ? 'Uredite postavke konfiguracije ove revizije.'
                : 'Sačuvane postavke konfiguracije.'
            }}
          </p>
        </div>
        <button
          type="button"
          aria-label="Zatvori"
          class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
          @click="close"
        >
          <AppIcon name="close" class="size-5" />
        </button>
      </div>
      <div class="mt-7">
        <RevisionForm
          :model-value="modelValue"
          :endpoints="endpoints"
          :embedding-models="embeddingModels"
          :reranker-models="rerankerModels"
          :llm-models="llmModels"
          :uses-knowledge-base="usesKnowledgeBase"
          :llm-endpoint-name="revision?.llm_endpoint_name"
          :read-only="!editable"
          :disabled="!editable || saving"
          @update:model-value="emit('update:modelValue', $event)"
          @endpoint-change="emit('endpointChange', $event)"
        />
      </div>
      <p v-if="error" role="alert" class="mt-6 text-body-md text-error">{{ error }}</p>
      <div class="mt-8 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          :disabled="saving"
          class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover"
          @click="close"
        >
          {{ editable ? 'Otkaži' : 'Zatvori' }}
        </button>
        <button
          v-if="editable"
          type="submit"
          :disabled="saving"
          class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
        >
          <span
            v-if="saving"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ saving ? 'Čuvanje…' : 'Sačuvaj nacrt' }}
        </button>
      </div>
    </form>
  </dialog>
</template>
