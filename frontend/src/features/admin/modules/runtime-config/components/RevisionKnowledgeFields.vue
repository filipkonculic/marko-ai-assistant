<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import type { KnowledgeBaseRevisionSettings, ModelCatalogEntry, RevisionPayload } from '../types'

defineProps<{ embeddingModels: ModelCatalogEntry[]; disabled?: boolean }>()
const model = defineModel<RevisionPayload>({ required: true })

function update<K extends keyof KnowledgeBaseRevisionSettings>(
  key: K,
  value: KnowledgeBaseRevisionSettings[K],
) {
  if (!model.value.knowledge_settings) return
  model.value = {
    ...model.value,
    knowledge_settings: { ...model.value.knowledge_settings, [key]: value },
  }
}
const numberValue = (value: number | null) => (value === null ? '' : String(value))
const nullableNumber = (value: string) => (value === '' ? null : Number(value))
</script>

<template>
  <fieldset class="space-y-5" :disabled="disabled">
    <legend class="text-headline-sm text-primary">Instrukcije</legend>
    <label class="block text-label-md text-primary"
      >Sistemski prompt
      <textarea
        :value="model.knowledge_settings?.system_prompt"
        rows="7"
        required
        class="mt-2 w-full resize-y rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-3 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
        @input="update('system_prompt', ($event.target as HTMLTextAreaElement).value)"
      />
    </label>
    <label class="block text-label-md text-primary"
      >Rezervni odgovor
      <textarea
        :value="model.knowledge_settings?.fallback_answer"
        rows="3"
        required
        class="mt-2 w-full resize-y rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-3 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
        @input="update('fallback_answer', ($event.target as HTMLTextAreaElement).value)"
      />
    </label>
  </fieldset>
  <fieldset class="space-y-5" :disabled="disabled">
    <legend class="text-headline-sm text-primary">Pretraga i indeks</legend>
    <div class="grid gap-5 sm:grid-cols-2">
      <label class="relative block text-label-md text-primary"
        >Embedding model
        <select
          :value="model.knowledge_settings?.embedding_model"
          required
          class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          @change="
            update('embedding_model', nullableNumber(($event.target as HTMLSelectElement).value))
          "
        >
          <option v-for="item in embeddingModels" :key="item.id" :value="item.id">
            {{ item.display_name }}
          </option>
        </select>
        <AppIcon
          name="chevron-down"
          class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
        />
      </label>
      <AppInput
        id="chunk-size"
        :model-value="numberValue(model.knowledge_settings?.chunk_size ?? null)"
        label="Veličina segmenta"
        type="number"
        min="1"
        required
        @update:model-value="update('chunk_size', nullableNumber($event))"
      />
      <AppInput
        id="retrieval-top-k"
        :model-value="numberValue(model.knowledge_settings?.retrieval_top_k ?? null)"
        label="Broj rezultata pretrage"
        type="number"
        min="1"
        required
        @update:model-value="update('retrieval_top_k', nullableNumber($event))"
      />
      <AppInput
        id="min-relevance"
        :model-value="numberValue(model.knowledge_settings?.min_relevance_score ?? null)"
        label="Minimalna relevantnost"
        optional
        type="number"
        step="0.01"
        @update:model-value="update('min_relevance_score', nullableNumber($event))"
      />
      <label class="relative block text-label-md text-primary"
        >Vector store implementacija
        <select
          id="vector-store"
          :value="model.knowledge_settings?.vector_store_implementation"
          required
          class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          @change="
            update('vector_store_implementation', ($event.target as HTMLSelectElement).value)
          "
        >
          <option value="numpy">NumPy</option>
          <option value="pgvector">PostgreSQL (pgvector)</option>
        </select>
        <AppIcon
          name="chevron-down"
          class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
        />
      </label>
    </div>
  </fieldset>
</template>
