<script setup lang="ts">
import AppIcon from '../../../../components/ui/AppIcon.vue'
import DocumentStatusBadge from './DocumentStatusBadge.vue'
import type { DocumentVersion } from '../types'

defineProps<{ versions: DocumentVersion[]; processingId: number | null }>()
defineEmits<{ ingest: [version: DocumentVersion] }>()

const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})
</script>

<template>
  <div v-if="versions.length" class="divide-y divide-border-subtle">
    <article
      v-for="version in versions"
      :key="version.id"
      class="grid gap-4 py-5 first:pt-0 last:pb-0 md:grid-cols-[minmax(0,1fr)_auto] md:items-center"
    >
      <div class="flex min-w-0 gap-3">
        <span
          class="relative flex size-10 shrink-0 items-center justify-center rounded-control bg-surface-subtle text-secondary"
        >
          <AppIcon name="docx" class="size-6" />
          <span
            v-if="version.is_active"
            class="absolute -right-1 -bottom-1 flex size-4 items-center justify-center rounded-full border-2 border-surface bg-emerald-700 text-white"
            aria-label="Aktivna verzija"
            title="Aktivna verzija"
          >
            <AppIcon name="check" class="size-2.5" />
          </span>
        </span>
        <div class="min-w-0">
          <h3 class="truncate text-label-md text-primary" :title="version.original_filename">
            {{ version.original_filename }}
          </h3>
          <p class="mt-1 text-code-sm text-secondary">
            Verzija {{ version.version_number }} ({{ version.chunk_count }} segmenata),
            {{ dateFormatter.format(new Date(version.created_at)) }}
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
      <div class="flex flex-wrap items-center gap-3 md:justify-end">
        <DocumentStatusBadge :status="version.status" />
        <button
          v-if="version.status === 'pending' || version.status === 'failed'"
          type="button"
          :disabled="processingId !== null"
          class="inline-flex min-h-10 items-center gap-2 rounded-full bg-primary-container px-4 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          @click="$emit('ingest', version)"
        >
          <span
            v-if="processingId === version.id"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ processingId === version.id ? 'Obrada…' : 'Pokreni obradu' }}
        </button>
      </div>
    </article>
  </div>
  <div v-else class="rounded-card border border-dashed border-border-prominent p-8 text-center">
    <AppIcon name="file" class="mx-auto size-7 text-secondary" />
    <p class="mt-3 text-label-md text-primary">Još nema verzija</p>
    <p class="mt-1 text-body-md text-secondary">Dodajte prvi DOCX fajl za ovaj dokument.</p>
  </div>
</template>
