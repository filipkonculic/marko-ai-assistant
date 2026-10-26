<script setup lang="ts">
import AppInput from '../../../../../components/ui/AppInput.vue'
import type { LlmEndpointPayload } from '../types'

withDefaults(defineProps<{ disabled?: boolean; editing?: boolean }>(), {
  disabled: false,
  editing: false,
})
const model = defineModel<LlmEndpointPayload & { api_key: string }>({ required: true })
</script>

<template>
  <div class="space-y-6">
    <AppInput
      id="endpoint-name"
      v-model.trim="model.name"
      label="Naziv"
      required
      :disabled="disabled"
    />
    <AppInput
      id="endpoint-url"
      v-model.trim="model.base_url"
      label="Bazni URL"
      type="url"
      required
      :disabled="disabled"
    />
    <AppInput
      id="endpoint-key"
      v-model="model.api_key"
      label="API ključ"
      optional
      type="password"
      :placeholder="editing ? 'Ostavite prazno da zadržite postojeći' : ''"
      :disabled="disabled"
    />
  </div>
</template>
