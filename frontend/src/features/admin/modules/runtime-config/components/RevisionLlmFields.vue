<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppInput from '../../../../../components/ui/AppInput.vue'
import type { LlmEndpoint, RevisionPayload } from '../types'

defineProps<{
  endpoints: LlmEndpoint[]
  models: string[]
  endpointName?: string | null
  readOnly?: boolean
  disabled?: boolean
}>()
const model = defineModel<RevisionPayload>({ required: true })
const emit = defineEmits<{ endpointChange: [id: number] }>()

function update<K extends keyof RevisionPayload>(key: K, value: RevisionPayload[K]) {
  model.value = { ...model.value, [key]: value }
}
const numberValue = (value: number | null) => (value === null ? '' : String(value))
const nullableNumber = (value: string) => (value === '' ? null : Number(value))

function selectEndpoint(event: Event) {
  const endpointId = nullableNumber((event.target as HTMLSelectElement).value)
  model.value = { ...model.value, llm_endpoint: endpointId, llm_model_name: '' }
  if (endpointId !== null) emit('endpointChange', endpointId)
}
</script>

<template>
  <fieldset class="space-y-5" :disabled="disabled">
    <legend class="text-headline-sm text-primary">Jezički model</legend>
    <div class="grid gap-5 sm:grid-cols-2">
      <label class="relative block text-label-md text-primary">
        LLM endpoint
        <p
          v-if="readOnly"
          class="mt-2 flex min-h-11 w-full items-center rounded-control border border-border-subtle bg-surface-container-lowest px-3 text-body-md text-primary opacity-60"
        >
          {{ endpointName }}
        </p>
        <select
          v-else
          :value="model.llm_endpoint"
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
          {{ model.llm_model_name }}
        </p>
        <select
          v-else
          :value="model.llm_model_name"
          :disabled="disabled || !models.length"
          required
          class="mt-2 h-11 w-full appearance-none rounded-control border border-border-subtle bg-surface-container-lowest py-2.5 pr-10 pl-4 text-body-md text-primary transition-colors duration-75 focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
          @change="update('llm_model_name', ($event.target as HTMLSelectElement).value)"
        >
          <option v-for="item in models" :key="item" :value="item">{{ item }}</option>
        </select>
        <AppIcon
          v-if="!readOnly && models.length"
          name="chevron-down"
          class="pointer-events-none absolute right-3 bottom-3 size-[18px] text-secondary"
        />
      </label>
      <AppInput
        id="llm-temperature"
        :model-value="numberValue(model.llm_temperature)"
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
        :model-value="numberValue(model.llm_max_tokens)"
        label="Maksimalno tokena"
        type="number"
        min="1"
        required
        @update:model-value="update('llm_max_tokens', nullableNumber($event))"
      />
      <AppInput
        id="llm-timeout"
        :model-value="numberValue(model.llm_timeout_seconds)"
        label="Timeout (sekunde)"
        type="number"
        min="1"
        required
        @update:model-value="update('llm_timeout_seconds', nullableNumber($event))"
      />
    </div>
  </fieldset>
</template>
