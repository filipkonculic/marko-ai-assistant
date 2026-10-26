<script setup lang="ts">
import { computed } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import type { LlmEndpoint, ModelCatalogEntry, RevisionPayload } from '../types'

const props = defineProps<{
  modelValue: RevisionPayload
  endpoints: LlmEndpoint[]
  embeddingModels: ModelCatalogEntry[]
  rerankerModels: ModelCatalogEntry[]
  llmModels: string[]
  llmEndpointName?: string | null
  readOnly?: boolean
  disabled?: boolean
}>()
const emit = defineEmits<{
  'update:modelValue': [value: RevisionPayload]
  endpointChange: [id: number]
}>()

const form = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value),
})

function update<K extends keyof RevisionPayload>(key: K, value: RevisionPayload[K]) {
  form.value = { ...form.value, [key]: value }
}

function numberValue(value: number | null) {
  return value === null ? '' : String(value)
}

function nullableNumber(value: string) {
  return value === '' ? null : Number(value)
}

function selectEndpoint(event: Event) {
  const endpointId = nullableNumber((event.target as HTMLSelectElement).value)
  form.value = { ...form.value, llm_endpoint: endpointId, llm_model_name: '' }
  if (endpointId !== null) emit('endpointChange', endpointId)
}
</script>

<template>
  <div class="space-y-7">
    <fieldset class="space-y-5" :disabled="disabled">
      <legend class="text-headline-sm text-primary">Jezički model</legend>
      <div class="grid gap-5 sm:grid-cols-2">
        <label class="relative block text-label-md text-primary">
          LLM endpoint
          <p
            v-if="readOnly"
            class="mt-2 flex min-h-11 w-full items-center rounded-control border border-border-subtle bg-surface-container-lowest px-3 text-body-md text-primary opacity-60"
          >
            {{ llmEndpointName || 'Nije odabran' }}
          </p>
          <select
            v-else
            :value="form.llm_endpoint"
            required
            class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
            @change="selectEndpoint"
          >
            <option v-for="endpoint in endpoints" :key="endpoint.id" :value="endpoint.id">
              {{ endpoint.name }}
            </option>
          </select>
          <AppIcon
            v-if="!readOnly"
            name="chevron-down"
            class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
          />
        </label>
        <label class="relative block text-label-md text-primary">
          LLM model
          <p
            v-if="readOnly"
            class="mt-2 flex min-h-11 w-full items-center rounded-control border border-border-subtle bg-surface-container-lowest px-3 text-body-md text-primary opacity-60"
          >
            {{ form.llm_model_name }}
          </p>
          <select
            v-else
            :value="form.llm_model_name"
            :disabled="disabled || !llmModels.length"
            required
            class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
            @change="update('llm_model_name', ($event.target as HTMLSelectElement).value)"
          >
            <option v-for="model in llmModels" :key="model" :value="model">{{ model }}</option>
          </select>
          <AppIcon
            v-if="!readOnly && llmModels.length"
            name="chevron-down"
            class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
          />
        </label>
        <AppInput
          id="llm-temperature"
          :model-value="numberValue(form.llm_temperature)"
          label="Temperatura"
          type="number"
          min="0"
          max="2"
          step="0.1"
          required
          @update:model-value="update('llm_temperature', nullableNumber($event))"
        />
        <AppInput
          id="llm-max-tokens"
          :model-value="numberValue(form.llm_max_tokens)"
          label="Maksimalno tokena"
          type="number"
          min="1"
          required
          @update:model-value="update('llm_max_tokens', nullableNumber($event))"
        />
        <AppInput
          id="llm-timeout"
          :model-value="numberValue(form.llm_timeout_seconds)"
          label="Timeout (sekunde)"
          type="number"
          min="1"
          required
          @update:model-value="update('llm_timeout_seconds', nullableNumber($event))"
        />
      </div>
    </fieldset>

    <fieldset class="space-y-5" :disabled="disabled">
      <legend class="text-headline-sm text-primary">Instrukcije</legend>
      <label class="block text-label-md text-primary"
        >Sistemska pravila
        <textarea
          :value="form.system_rules"
          rows="7"
          required
          class="mt-2 w-full resize-y rounded-control border border-border-subtle bg-surface-container-lowest px-4 py-3 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          @input="update('system_rules', ($event.target as HTMLTextAreaElement).value)"
        />
      </label>
      <label class="block text-label-md text-primary"
        >Rezervni odgovor
        <textarea
          :value="form.fallback_answer"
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
            :value="form.embedding_model"
            required
            class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
            @change="
              update('embedding_model', nullableNumber(($event.target as HTMLSelectElement).value))
            "
          >
            <option v-for="model in embeddingModels" :key="model.id" :value="model.id">
              {{ model.display_name }}
            </option>
          </select>
          <AppIcon
            name="chevron-down"
            class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
          />
        </label>
        <AppInput
          id="chunk-size"
          :model-value="numberValue(form.chunk_size)"
          label="Veličina segmenta"
          type="number"
          min="1"
          required
          @update:model-value="update('chunk_size', nullableNumber($event))"
        />
        <AppInput
          id="retrieval-top-k"
          :model-value="numberValue(form.retrieval_top_k)"
          label="Broj rezultata pretrage"
          type="number"
          min="1"
          required
          @update:model-value="update('retrieval_top_k', nullableNumber($event))"
        />
        <AppInput
          id="min-relevance"
          :model-value="form.min_relevance_score === null ? '' : String(form.min_relevance_score)"
          label="Minimalna relevantnost"
          optional
          type="number"
          step="0.01"
          @update:model-value="update('min_relevance_score', $event === '' ? null : Number($event))"
        />
        <label class="relative block text-label-md text-primary">
          Vector store implementacija
          <select
            id="vector-store"
            :value="form.vector_store_implementation"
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

    <fieldset class="space-y-5" :disabled="disabled">
      <legend class="text-headline-sm text-primary">Reranking</legend>
      <div class="flex items-center justify-between gap-5">
        <span>
          <span class="block text-label-md text-primary">Koristi reranking</span>
          <span class="mt-1 block text-body-md text-secondary">
            Ponovo rangira rezultate pretrage radi preciznijeg odabira izvora.
          </span>
        </span>
        <label class="relative inline-flex shrink-0 items-center">
          <span class="sr-only">Koristi reranking</span>
          <input
            :checked="form.use_reranking"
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
            :value="form.reranker_model ?? ''"
            :disabled="disabled || !form.use_reranking"
            required
            class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
            @change="
              update('reranker_model', nullableNumber(($event.target as HTMLSelectElement).value))
            "
          >
            <option v-for="model in rerankerModels" :key="model.id" :value="model.id">
              {{ model.display_name }}
            </option>
          </select>
          <AppIcon
            name="chevron-down"
            class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
          />
        </label>
        <AppInput
          id="rerank-top-k"
          :model-value="numberValue(form.rerank_top_k)"
          label="Broj rerankiranih rezultata"
          type="number"
          min="1"
          required
          :disabled="disabled || !form.use_reranking"
          @update:model-value="update('rerank_top_k', nullableNumber($event))"
        />
        <AppInput
          id="min-rerank-score"
          :model-value="form.min_rerank_score === null ? '' : String(form.min_rerank_score)"
          label="Minimalni rerank rezultat"
          optional
          type="number"
          step="0.01"
          :disabled="disabled || !form.use_reranking"
          @update:model-value="update('min_rerank_score', $event === '' ? null : Number($event))"
        />
        <div class="flex items-center justify-between gap-5 sm:col-span-2">
          <span>
            <span class="block text-label-md text-primary">Koristi marginu rezultata</span>
            <span class="mt-1 block text-body-md text-secondary">
              Za odgovor zahtijeva dovoljnu razliku između najbolje rangiranih rezultata.
            </span>
          </span>
          <label class="relative inline-flex shrink-0 items-center">
            <span class="sr-only">Koristi marginu rezultata</span>
            <input
              :checked="form.use_rerank_score_margin"
              type="checkbox"
              :disabled="disabled || !form.use_reranking"
              class="peer sr-only"
              @change="
                update('use_rerank_score_margin', ($event.target as HTMLInputElement).checked)
              "
            />
            <span
              class="h-6 w-11 rounded-full border border-border-prominent bg-surface-subtle transition-colors peer-checked:border-primary-container peer-checked:bg-primary-container peer-disabled:opacity-60 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-4 peer-focus-visible:outline-primary-container after:absolute after:top-1 after:left-1 after:size-4 after:rounded-full after:bg-secondary after:transition-transform peer-checked:after:translate-x-5 peer-checked:after:bg-on-primary"
            />
          </label>
        </div>
        <AppInput
          id="rerank-margin"
          :model-value="form.rerank_score_margin === null ? '' : String(form.rerank_score_margin)"
          label="Margina rerank rezultata"
          type="number"
          step="0.01"
          :disabled="disabled || !form.use_reranking || !form.use_rerank_score_margin"
          @update:model-value="update('rerank_score_margin', $event === '' ? null : Number($event))"
        />
      </div>
    </fieldset>
  </div>
</template>
