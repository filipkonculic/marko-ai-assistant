<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import { usePagination } from '../../../../../composables/usePagination'
import type { DocumentVersion } from '../types'

const props = defineProps<{ versions: DocumentVersion[]; activatingId: number | null }>()
const emit = defineEmits<{ activate: [version: DocumentVersion] }>()
const confirmationDialog = ref<HTMLDialogElement | null>(null)
const selectedVersion = ref<DocumentVersion | null>(null)
const confirmationBusy = ref(false)
const activationStarted = ref(false)

const sortedVersions = computed(() =>
  [...props.versions].sort((first, second) => second.version_number - first.version_number),
)
const pagination = usePagination(sortedVersions)

function canActivate(version: DocumentVersion) {
  return props.activatingId === null && !version.is_current
}

function openConfirmation(version: DocumentVersion) {
  if (!canActivate(version)) return
  selectedVersion.value = version
  confirmationDialog.value?.showModal()
}

function closeConfirmation() {
  if (confirmationBusy.value) return
  confirmationDialog.value?.close()
  selectedVersion.value = null
}

function confirmActivation() {
  if (!selectedVersion.value || confirmationBusy.value) return
  confirmationBusy.value = true
  emit('activate', selectedVersion.value)
}

function handleCancel(event: Event) {
  if (confirmationBusy.value) event.preventDefault()
}

watch(
  () => props.activatingId,
  (activatingId) => {
    if (!confirmationBusy.value) return
    if (activatingId === selectedVersion.value?.id) {
      activationStarted.value = true
      return
    }
    if (activationStarted.value && activatingId === null) {
      confirmationBusy.value = false
      activationStarted.value = false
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
  <div
    v-if="sortedVersions.length"
    class="overflow-hidden rounded-card border border-border-subtle"
  >
    <div class="divide-y divide-border-subtle">
      <article
        v-for="version in pagination.paginatedItems.value"
        :key="version.id"
        class="grid gap-4 px-5 py-5 md:grid-cols-[minmax(0,1fr)_auto] md:items-center"
      >
        <div class="flex min-w-0 gap-3">
          <span
            class="relative flex size-10 shrink-0 items-center justify-center rounded-control bg-surface-subtle text-secondary"
          >
            <AppIcon name="docx" class="size-6" />
          </span>
          <div class="min-w-0">
            <h3 class="truncate text-label-md text-primary" :title="version.original_filename">
              {{ version.original_filename }}
            </h3>
            <p class="mt-1 text-code-sm text-secondary">
              Verzija {{ version.version_number }},
              {{ dateFormatter.format(new Date(version.created_at)) }}
            </p>
          </div>
        </div>
        <div class="flex min-h-10 items-center justify-end gap-1 pr-4">
          <button
            v-if="canActivate(version)"
            type="button"
            :aria-label="`Aktiviraj verziju ${version.version_number}`"
            title="Aktiviraj verziju"
            class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
            @click="openConfirmation(version)"
          >
            <AppIcon name="check" class="size-[18px]" />
          </button>
          <span class="flex min-h-10 w-3 items-center justify-center">
            <span
              :class="version.is_current ? 'bg-emerald-600' : 'bg-secondary-fixed-dim'"
              class="size-2 rounded-full"
              :aria-label="version.is_current ? 'Trenutna verzija' : undefined"
              :title="version.is_current ? 'Trenutna verzija' : undefined"
            />
          </span>
        </div>
      </article>
    </div>
    <AppPagination
      v-model:page="pagination.page.value"
      :page-count="pagination.pageCount.value"
      :range-start="pagination.rangeStart.value"
      :range-end="pagination.rangeEnd.value"
      :total="pagination.total.value"
    />
  </div>
  <div v-else class="rounded-card border border-dashed border-border-prominent p-8 text-center">
    <AppIcon name="file" class="mx-auto size-7 text-secondary" />
    <p class="mt-3 text-label-md text-primary">Još nema verzija</p>
    <p class="mt-1 text-body-md text-secondary">Dodajte prvi fajl za ovaj dokument.</p>
  </div>

  <dialog
    ref="confirmationDialog"
    aria-labelledby="activate-version-title"
    class="m-auto w-[calc(100%-2rem)] max-w-md rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
    @click.self="closeConfirmation"
    @cancel="handleCancel"
  >
    <div class="p-6 sm:p-7">
      <div class="flex items-start justify-between gap-4">
        <h2 id="activate-version-title" class="mt-2 text-headline-sm text-primary">
          Aktiviraj verziju?
        </h2>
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
      <p class="mt-3 text-body-md text-secondary">
        Aktiviranje će ponovo izgraditi baze znanja svih funkcionalnosti koje koriste ovaj dokument.
      </p>
      <p class="mt-3 break-words text-body-md text-secondary">
        <strong class="text-primary">
          Verzija {{ selectedVersion?.version_number }},
          {{ selectedVersion ? dateFormatter.format(new Date(selectedVersion.created_at)) : '' }}
        </strong>
      </p>
      <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          :disabled="confirmationBusy"
          class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:cursor-wait disabled:opacity-50"
          @click="closeConfirmation"
        >
          Otkaži
        </button>
        <button
          type="button"
          :disabled="confirmationBusy"
          class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          @click="confirmActivation"
        >
          <span
            v-if="confirmationBusy"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          {{ confirmationBusy ? 'Aktiviranje…' : 'Aktiviraj verziju' }}
        </button>
      </div>
    </div>
  </dialog>
</template>
