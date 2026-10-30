<script setup lang="ts">
import RevisionKnowledgeFields from './RevisionKnowledgeFields.vue'
import RevisionLlmFields from './RevisionLlmFields.vue'
import RevisionRerankingFields from './RevisionRerankingFields.vue'
import type { LlmEndpoint, ModelCatalogEntry, RevisionPayload } from '../types'

defineProps<{
  endpoints: LlmEndpoint[]
  embeddingModels: ModelCatalogEntry[]
  rerankerModels: ModelCatalogEntry[]
  llmModels: string[]
  llmEndpointName?: string | null
  usesKnowledgeBase: boolean
  readOnly?: boolean
  disabled?: boolean
}>()
const model = defineModel<RevisionPayload>({ required: true })
const emit = defineEmits<{ endpointChange: [id: number] }>()
</script>

<template>
  <div class="space-y-7">
    <RevisionLlmFields
      v-model="model"
      :endpoints="endpoints"
      :models="llmModels"
      :endpoint-name="llmEndpointName"
      :read-only="readOnly"
      :disabled="disabled"
      @endpoint-change="emit('endpointChange', $event)"
    />
    <RevisionKnowledgeFields
      v-if="usesKnowledgeBase"
      v-model="model"
      :embedding-models="embeddingModels"
      :disabled="disabled"
    />
    <RevisionRerankingFields
      v-if="usesKnowledgeBase"
      v-model="model"
      :models="rerankerModels"
      :disabled="disabled"
    />
  </div>
</template>
