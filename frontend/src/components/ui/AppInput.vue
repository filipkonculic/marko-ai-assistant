<script setup lang="ts">
import { ref } from 'vue'
defineOptions({ inheritAttrs: false })
withDefaults(
  defineProps<{
    id: string
    label: string
    type?: string
    error?: string
    compactLabel?: boolean
    optional?: boolean
  }>(),
  { type: 'text', error: '', compactLabel: false, optional: false },
)
const model = defineModel<string>({ required: true })
const input = ref<HTMLInputElement | null>(null)
defineExpose({ focus: () => input.value?.focus() })
</script>

<template>
  <div>
    <label
      :for="id"
      :class="compactLabel ? 'mb-1' : 'mb-2'"
      class="block text-label-md text-primary"
    >
      {{ label }}
      <span v-if="optional" class="font-normal text-secondary">(opciono)</span>
    </label>
    <div class="relative flex items-center">
      <span v-if="$slots.leading" class="pointer-events-none absolute left-3 text-secondary">
        <slot name="leading" />
      </span>
      <input
        :id="id"
        ref="input"
        v-model="model"
        :type="type"
        :aria-invalid="error ? true : undefined"
        :aria-describedby="error ? id + '-error' : undefined"
        v-bind="$attrs"
        :class="[
          $slots.leading ? 'pl-10' : 'pl-4',
          $slots.trailing ? 'pr-12' : 'pr-4',
          error ? 'border-error' : 'border-border-subtle focus:border-secondary/50',
        ]"
        class="w-full rounded-control border bg-surface-container-lowest py-2.5 text-body-md text-primary transition-colors duration-75 placeholder:text-secondary-fixed-dim focus:ring-2 focus:ring-border-subtle focus-visible:outline-none disabled:opacity-60"
      />
      <div v-if="$slots.trailing" class="absolute right-1"><slot name="trailing" /></div>
    </div>
    <p v-if="error" :id="id + '-error'" class="mt-2 text-label-md text-error">{{ error }}</p>
  </div>
</template>
