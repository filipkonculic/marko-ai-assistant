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
    <fieldset>
      <legend class="sr-only">Status endpointa</legend>
      <div class="flex items-center justify-between gap-5">
        <div>
          <p class="text-label-md text-primary">Aktivan endpoint</p>
          <p class="mt-1 text-body-md text-secondary">
            {{
              model.is_active
                ? 'Endpoint je dostupan za korištenje u konfiguracijama.'
                : 'Endpoint se ne može izabrati u novim konfiguracijama.'
            }}
          </p>
        </div>
        <label class="relative inline-flex shrink-0 items-center"
          ><span class="sr-only">Aktivan endpoint</span
          ><input
            v-model="model.is_active"
            type="checkbox"
            :disabled="disabled"
            class="peer sr-only" /><span
            class="h-6 w-11 rounded-full border border-border-prominent bg-surface-subtle transition-colors peer-checked:border-primary-container peer-checked:bg-primary-container peer-disabled:opacity-60 peer-focus-visible:outline-2 peer-focus-visible:outline-offset-4 peer-focus-visible:outline-primary-container after:absolute after:top-1 after:left-1 after:size-4 after:rounded-full after:bg-secondary after:transition-transform peer-checked:after:translate-x-5 peer-checked:after:bg-on-primary"
        /></label>
      </div>
    </fieldset>
  </div>
</template>
