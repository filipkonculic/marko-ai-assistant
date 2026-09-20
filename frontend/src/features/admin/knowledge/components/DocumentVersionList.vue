<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import AppIcon from '../../../../components/ui/AppIcon.vue'
import type { DocumentVersion, DocumentVersionStatus } from '../types'

const props = defineProps<{ versions: DocumentVersion[]; processingId: number | null }>()
const emit = defineEmits<{ ingest: [version: DocumentVersion] }>()
const confirmationDialog = ref<HTMLDialogElement | null>(null)
const selectedVersion = ref<DocumentVersion | null>(null)
const confirmationBusy = ref(false)
const processingStarted = ref(false)

const sortedVersions = computed(() =>
  [...props.versions].sort((first, second) => second.version_number - first.version_number),
)

const statusIcons = {
  pending: 'minus',
  processing: 'loader',
  ready: 'check',
  failed: 'close',
} as const

const statusLabels: Record<DocumentVersionStatus, string> = {
  pending: 'Čeka obradu',
  processing: 'Obrada u toku',
  ready: 'Obrada završena',
  failed: 'Obrada nije uspjela',
}

const statusClasses: Record<DocumentVersionStatus, string> = {
  pending: 'bg-amber-500 text-white',
  processing: 'bg-sky-600 text-white',
  ready: 'bg-emerald-700 text-white',
  failed: 'bg-error text-white',
}

function canRequestProcessing(version: DocumentVersion) {
  return (
    props.processingId === null && (version.status === 'pending' || version.status === 'failed')
  )
}

function openConfirmation(version: DocumentVersion) {
  if (!canRequestProcessing(version)) return
  selectedVersion.value = version
  confirmationDialog.value?.showModal()
}

function closeConfirmation() {
  if (confirmationBusy.value) return
  confirmationDialog.value?.close()
  selectedVersion.value = null
}

function confirmProcessing() {
  if (!selectedVersion.value || confirmationBusy.value) return
  confirmationBusy.value = true
  emit('ingest', selectedVersion.value)
}

function handleCancel(event: Event) {
  if (confirmationBusy.value) event.preventDefault()
}

watch(
  () => props.processingId,
  (processingId) => {
    if (!confirmationBusy.value) return
    if (processingId === selectedVersion.value?.id) {
      processingStarted.value = true
      return
    }
    if (processingStarted.value && processingId === null) {
      confirmationBusy.value = false
      processingStarted.value = false
      confirmationDialog.value?.close()
      selectedVersion.value = null
    }
  },
)

const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})
</script>

<template>
  <div v-if="sortedVersions.length" class="divide-y divide-border-subtle">
    <article
      v-for="version in sortedVersions"
      :key="version.id"
      :class="
        canRequestProcessing(version)
          ? 'cursor-pointer hover:bg-interactive-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary-container'
          : ''
      "
      :role="canRequestProcessing(version) ? 'button' : undefined"
      :tabindex="canRequestProcessing(version) ? 0 : undefined"
      class="grid gap-4 rounded-control px-3 py-5 first:pt-3 last:pb-3 md:grid-cols-[minmax(0,1fr)_auto] md:items-center"
      @click="openConfirmation(version)"
      @keydown.enter="openConfirmation(version)"
      @keydown.space.prevent="openConfirmation(version)"
    >
      <div class="flex min-w-0 gap-3">
        <span
          class="relative flex size-10 shrink-0 items-center justify-center rounded-control bg-surface-subtle text-secondary"
        >
          <AppIcon name="docx" class="size-6" />
          <span
            :class="statusClasses[version.status]"
            class="absolute -right-1 -bottom-1 flex size-4 items-center justify-center rounded-full border-2 border-surface"
            :aria-label="statusLabels[version.status]"
            :title="statusLabels[version.status]"
          >
            <AppIcon
              :name="statusIcons[version.status]"
              :class="['size-2.5', version.status === 'processing' ? 'animate-spin' : '']"
            />
          </span>
        </span>
        <div class="min-w-0">
          <h3 class="truncate text-label-md text-primary" :title="version.original_filename">
            {{ version.original_filename }}
          </h3>
          <p class="mt-1 text-code-sm text-secondary">
            Verzija {{ version.version_number }},
            {{ dateFormatter.format(new Date(version.created_at)) }}
            <template v-if="version.chunk_count">({{ version.chunk_count }} segmenata)</template>
          </p>
          <p
            v-if="version.processing_error"
            role="alert"
            class="mt-2 rounded-control bg-error-container p-3 text-body-md text-on-error-container"
          >
            {{ version.processing_error }}
          </p>
        </div>
      </div>
      <div class="flex min-h-10 items-center justify-end pr-4">
        <span class="flex min-h-10 w-3 items-center justify-center">
          <span
            :class="version.is_active ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
            class="size-2 rounded-full"
            :aria-label="version.is_active ? 'Aktivna verzija' : undefined"
            :title="version.is_active ? 'Aktivna verzija' : undefined"
          />
        </span>
      </div>
    </article>
  </div>
  <div v-else class="rounded-card border border-dashed border-border-prominent p-8 text-center">
    <AppIcon name="file" class="mx-auto size-7 text-secondary" />
    <p class="mt-3 text-label-md text-primary">Još nema verzija</p>
    <p class="mt-1 text-body-md text-secondary">Dodajte prvi DOCX fajl za ovaj dokument.</p>
  </div>

  <dialog
    ref="confirmationDialog"
    aria-labelledby="process-version-title"
    class="m-auto w-[calc(100%-2rem)] max-w-md rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
    @click.self="closeConfirmation"
    @cancel="handleCancel"
  >
    <div class="p-6 sm:p-7">
      <div class="flex items-start justify-between gap-4">
        <div>
          <h2 id="process-version-title" class="mt-2 text-headline-sm text-primary">
            Pokrenuti obradu verzije?
          </h2>
        </div>
        <button
          type="button"
          aria-label="Zatvori"
          :disabled="confirmationBusy"
          class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover disabled:cursor-wait disabled:opacity-50"
          @click="closeConfirmation"
        >
          <AppIcon name="close" class="size-5" />
        </button>
      </div>
      <p class="mt-4 text-body-md text-secondary">
        Obrada će pripremiti ovu verziju za korištenje u odgovorima.
      </p>
      <p class="mt-3 break-words rounded-control bg-surface-subtle p-3 text-label-md text-primary">
        Verzija {{ selectedVersion?.version_number }},
        {{ selectedVersion ? dateFormatter.format(new Date(selectedVersion.created_at)) : '' }}
        <template v-if="selectedVersion?.chunk_count">
          ({{ selectedVersion.chunk_count }} segmenata)
        </template>
      </p>
      <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          :disabled="confirmationBusy"
          class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:cursor-wait disabled:opacity-50"
          @click="closeConfirmation"
        >
          Odustani
        </button>
        <button
          type="button"
          :disabled="confirmationBusy"
          class="inline-flex min-h-11 min-w-36 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-70"
          @click="confirmProcessing"
        >
          <span
            v-if="confirmationBusy"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ confirmationBusy ? 'Obrada…' : 'Pokreni obradu' }}
        </button>
      </div>
    </div>
  </dialog>
</template>
