<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from './AppIcon.vue'

const props = withDefaults(
  defineProps<{
    id: string
    title: string
    description: string
    subject?: string
    busy: boolean
    error: string
    confirmLabel?: string
    busyLabel?: string
  }>(),
  { subject: '', confirmLabel: 'Obriši', busyLabel: 'Brisanje…' },
)
const emit = defineEmits<{ confirm: []; close: [] }>()
const dialog = ref<HTMLDialogElement | null>(null)

function showModal() {
  dialog.value?.showModal()
}

function close() {
  dialog.value?.close()
}

function requestClose() {
  if (props.busy) return
  close()
  emit('close')
}

function handleCancel(event: Event) {
  if (props.busy) event.preventDefault()
  else emit('close')
}

defineExpose({ showModal, close })
</script>

<template>
  <dialog
    ref="dialog"
    :aria-labelledby="`${id}-title`"
    class="m-auto w-[calc(100%-2rem)] max-w-md rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
    @click.self="requestClose"
    @cancel="handleCancel"
  >
    <div class="p-6 sm:p-7">
      <div class="flex items-start justify-between gap-4">
        <h2 :id="`${id}-title`" class="mt-2 text-headline-sm text-primary">{{ title }}</h2>
        <button
          type="button"
          aria-label="Zatvori"
          :disabled="busy"
          class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover disabled:cursor-wait disabled:opacity-50"
          @click="requestClose"
        >
          <AppIcon name="close" class="size-5" />
        </button>
      </div>
      <p class="mt-3 text-body-md text-secondary">{{ description }}</p>
      <p v-if="subject" class="mt-3 break-words text-body-md text-secondary">
        <strong class="text-primary">{{ subject }}</strong>
      </p>
      <p v-if="error" role="alert" class="mt-4 text-body-md text-error">{{ error }}</p>
      <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          :disabled="busy"
          class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:cursor-wait disabled:opacity-50"
          @click="requestClose"
        >
          Otkaži
        </button>
        <button
          type="button"
          :disabled="busy"
          class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          @click="emit('confirm')"
        >
          <span
            v-if="busy"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ busy ? busyLabel : confirmLabel }}
        </button>
      </div>
    </div>
  </dialog>
</template>
