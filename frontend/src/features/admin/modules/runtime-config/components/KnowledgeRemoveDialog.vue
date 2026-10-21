<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import type { KnowledgeDocument } from '../../knowledge/types'

const props = defineProps<{
  documents: KnowledgeDocument[]
  removing: boolean
  error: string
}>()
const emit = defineEmits<{ remove: [] }>()
const dialog = ref<HTMLDialogElement | null>(null)

function showModal() {
  dialog.value?.showModal()
}

function close() {
  dialog.value?.close()
}

function requestClose() {
  if (!props.removing) close()
}

function handleCancel(event: Event) {
  if (props.removing) event.preventDefault()
}

defineExpose({ showModal, close })
</script>

<template>
  <dialog
    ref="dialog"
    aria-labelledby="remove-documents-title"
    class="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
    @click.self="requestClose"
    @cancel="handleCancel"
  >
    <div class="p-6 sm:p-8">
      <div class="flex items-start justify-between gap-4">
        <div>
          <h2 id="remove-documents-title" class="font-editorial text-headline-lg text-primary">
            Ukloni dokumente
          </h2>
          <p class="mt-2 text-body-md text-secondary">
            Izabrani dokumenti ostaju u opštoj bazi znanja. Uklanjanje ponovo gradi bazu znanja.
          </p>
        </div>
        <button
          type="button"
          aria-label="Zatvori"
          :disabled="removing"
          class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover disabled:opacity-60"
          @click="requestClose"
        >
          <AppIcon name="close" class="size-5" />
        </button>
      </div>

      <div class="mt-6 overflow-hidden rounded-card border border-border-subtle">
        <div class="max-h-80 divide-y divide-border-subtle overflow-y-auto pr-2">
          <div v-for="item in documents" :key="item.id" class="flex items-center gap-4 p-4">
            <span
              class="flex size-9 shrink-0 items-center justify-center rounded-full bg-surface-subtle"
            >
              <AppIcon name="docx" class="size-5" />
            </span>
            <span class="min-w-0 flex-1">
              <span class="block truncate text-label-md text-primary">{{ item.title }}</span>
              <span
                v-if="item.description"
                class="mt-0.5 block truncate text-code-sm text-secondary"
              >
                {{ item.description }}
              </span>
            </span>
          </div>
        </div>
      </div>

      <p
        v-if="error"
        role="alert"
        class="mt-5 rounded-control bg-error-container p-4 text-body-md text-on-error-container"
      >
        {{ error }}
      </p>

      <div class="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          :disabled="removing"
          class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
          @click="requestClose"
        >
          Otkaži
        </button>
        <button
          type="button"
          :disabled="removing || !documents.length"
          class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          @click="emit('remove')"
        >
          <span
            v-if="removing"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ removing ? 'Uklanjanje…' : 'Ukloni' }}
        </button>
      </div>
    </div>
  </dialog>
</template>
