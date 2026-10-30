<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import type { KnowledgeBaseRevisionSettings, ModelCatalogEntry, RevisionPayload } from '../types'

defineProps<{ models: ModelCatalogEntry[]; disabled?: boolean }>()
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
    <legend class="text-headline-sm text-primary">Reranking</legend>
    <div class="flex items-center justify-between gap-5">
      <span>
        <span class="block text-label-md text-primary">Koristi reranking</span>
        <span class="mt-1 block text-body-md text-secondary"
          >Ponovo rangira rezultate pretrage radi preciznijeg odabira izvora.</span
        >
      </span>
      <label class="relative inline-flex shrink-0 items-center">
        <span class="sr-only">Koristi reranking</span>
        <input
          :checked="model.knowledge_settings?.use_reranking"
          type="checkbox"
          :disabled="disabled"
          class="peer sr-only"
          @change="update('use_reranking', ($event.target as HTMLInputElement).checked)"
        />
        <span
          class="h-6 w-11 rounded-full border border-border-prominent bg-surface-subtle transition-colors peer-checked:border-primary-container peer-checked:bg-primary-container peer-disabled:opacity-60 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-4 peer-focus-visible:outline-primary-container after:absolute after:top-1 after:left-1 after:size-4 after:rounded-full after:bg-secondary after:transition-transform peer-checked:after:translate-x-5 peer-checked:after:bg-on-primary"
        />
      </label>
    </div>
    <div class="grid gap-5 sm:grid-cols-2">
      <label class="relative block text-label-md text-primary"
        >Reranker model
        <select
          :value="model.knowledge_settings?.reranker_model ?? ''"
          :disabled="disabled || !model.knowledge_settings?.use_reranking"
          required
          class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          @change="
            update('reranker_model', nullableNumber(($event.target as HTMLSelectElement).value))
          "
        >
          <option v-for="item in models" :key="item.id" :value="item.id">
            {{ item.display_name }}
          </option>
        </select>
        <AppIcon
          name="chevron-down"
          class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
        />
      </label>
      <AppInput
        id="rerank-top-k"
        :model-value="numberValue(model.knowledge_settings?.rerank_top_k ?? null)"
        label="Broj rerankiranih rezultata"
        type="number"
        min="1"
        required
        :disabled="disabled || !model.knowledge_settings?.use_reranking"
        @update:model-value="update('rerank_top_k', nullableNumber($event))"
      />
      <AppInput
        id="min-rerank-score"
        :model-value="numberValue(model.knowledge_settings?.min_rerank_score ?? null)"
        label="Minimalni rerank rezultat"
        optional
        type="number"
        step="0.01"
        :disabled="disabled || !model.knowledge_settings?.use_reranking"
        @update:model-value="update('min_rerank_score', nullableNumber($event))"
      />
      <div class="flex items-center justify-between gap-5 sm:col-span-2">
        <span>
          <span class="block text-label-md text-primary">Koristi marginu rezultata</span>
          <span class="mt-1 block text-body-md text-secondary"
            >Za odgovor zahtijeva dovoljnu razliku između najbolje rangiranih rezultata.</span
          >
        </span>
        <label class="relative inline-flex shrink-0 items-center">
          <span class="sr-only">Koristi marginu rezultata</span>
          <input
            :checked="model.knowledge_settings?.use_rerank_score_margin"
            type="checkbox"
            :disabled="disabled || !model.knowledge_settings?.use_reranking"
            class="peer sr-only"
            @change="update('use_rerank_score_margin', ($event.target as HTMLInputElement).checked)"
          />
          <span
            class="h-6 w-11 rounded-full border border-border-prominent bg-surface-subtle transition-colors peer-checked:border-primary-container peer-checked:bg-primary-container peer-disabled:opacity-60 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-4 peer-focus-visible:outline-primary-container after:absolute after:top-1 after:left-1 after:size-4 after:rounded-full after:bg-secondary after:transition-transform peer-checked:after:translate-x-5 peer-checked:after:bg-on-primary"
          />
        </label>
      </div>
      <AppInput
        id="rerank-margin"
        :model-value="numberValue(model.knowledge_settings?.rerank_score_margin ?? null)"
        label="Margina rerank rezultata"
        type="number"
        step="0.01"
        :disabled="
          disabled ||
          !model.knowledge_settings?.use_reranking ||
          !model.knowledge_settings?.use_rerank_score_margin
        "
        @update:model-value="update('rerank_score_margin', nullableNumber($event))"
      />
    </div>
  </fieldset>
</template>
