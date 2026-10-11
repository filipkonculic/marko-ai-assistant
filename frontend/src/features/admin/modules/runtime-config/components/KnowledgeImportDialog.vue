<script setup lang="ts">
import { computed, ref } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AdminEmptyState from '../../../components/AdminEmptyState.vue'
import type { KnowledgeDocument } from '../../knowledge/types'

const props = defineProps<{
  documents: KnowledgeDocument[]
  importing: boolean
  error: string
}>()
const emit = defineEmits<{ import: [documentIds: number[]] }>()
const dialog = ref<HTMLDialogElement | null>(null)
const search = ref('')
const selectedDocumentIds = ref<number[]>([])
const filteredDocuments = computed(() => {
  const query = search.value.trim().toLocaleLowerCase('sr-Latn')
  if (!query) return props.documents
  return props.documents.filter((document) =>
    [document.title, document.description, ...document.allowed_groups.map((group) => group.name)]
      .join(' ')
      .toLocaleLowerCase('sr-Latn')
      .includes(query),
  )
})
const allVisibleSelected = computed(
  () =>
    filteredDocuments.value.length > 0 &&
    filteredDocuments.value.every((document) => selectedDocumentIds.value.includes(document.id)),
)

function showModal() {
  search.value = ''
  selectedDocumentIds.value = []
  dialog.value?.showModal()
}
function close() {
  dialog.value?.close()
}
function requestClose() {
  if (!props.importing) close()
}
function toggleAllVisible() {
  const visibleIds = new Set(filteredDocuments.value.map((document) => document.id))
  selectedDocumentIds.value = allVisibleSelected.value
    ? selectedDocumentIds.value.filter((id) => !visibleIds.has(id))
    : [...new Set([...selectedDocumentIds.value, ...visibleIds])]
}

defineExpose({ showModal, close })
</script>

<template>
  <dialog
    ref="dialog"
    aria-labelledby="import-documents-title"
    class="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
    @click.self="requestClose"
  >
    <div class="p-6 sm:p-8">
      <div class="flex items-start justify-between gap-4">
        <div>
          <h2 id="import-documents-title" class="font-editorial text-headline-lg text-primary">
            Uvezi dokumente
          </h2>
          <p class="mt-2 text-body-md text-secondary">
            Izaberite dokumente iz opšte baze znanja. Uvoz ponovo gradi bazu znanja.
          </p>
        </div>
        <button
          type="button"
          aria-label="Zatvori"
          :disabled="importing"
          class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover disabled:opacity-60"
          @click="requestClose"
        >
          <AppIcon name="close" class="size-5" />
        </button>
      </div>
      <p
        v-if="error"
        role="alert"
        class="mt-5 rounded-control bg-error-container p-4 text-body-md text-on-error-container"
      >
        {{ error }}
      </p>
      <label v-if="documents.length" class="relative mt-6 block">
        <span class="sr-only">Pretraži dokumente za uvoz</span>
        <AppIcon
          name="search"
          class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary"
        />
        <input
          v-model="search"
          type="search"
          placeholder="Pretraži po nazivu, opisu ili grupi"
          class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pr-4 pl-10 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
        />
      </label>
      <div
        v-if="filteredDocuments.length"
        class="mt-4 overflow-hidden rounded-card border border-border-subtle"
      >
        <label
          class="flex min-h-11 cursor-pointer items-center border-b border-border-subtle bg-surface-subtle px-4"
        >
          <input
            type="checkbox"
            :checked="allVisibleSelected"
            :disabled="importing"
            aria-label="Odaberi sve dokumente"
            class="size-4 accent-primary-container"
            @change="toggleAllVisible"
          />
        </label>
        <div class="max-h-80 divide-y divide-border-subtle overflow-y-auto pr-2">
          <label
            v-for="document in filteredDocuments"
            :key="document.id"
            class="flex cursor-pointer items-center gap-4 p-4 hover:bg-interactive-hover"
          >
            <input
              v-model="selectedDocumentIds"
              type="checkbox"
              :value="document.id"
              :disabled="importing"
              :aria-label="`Odaberi dokument ${document.title}`"
              class="size-4 shrink-0 accent-primary-container"
            />
            <span
              class="flex size-9 shrink-0 items-center justify-center rounded-full bg-surface-subtle"
            >
              <AppIcon name="docx" class="size-5" />
            </span>
            <span class="min-w-0 flex-1">
              <span class="block truncate text-label-md text-primary">{{ document.title }}</span>
              <span
                v-if="document.description"
                class="mt-0.5 block truncate text-code-sm text-secondary"
              >
                {{ document.description }}
              </span>
            </span>
          </label>
        </div>
      </div>
      <AdminEmptyState
        v-else
        class="mt-4"
        :icon="documents.length ? 'search' : 'open-book'"
        :title="documents.length ? 'Nema rezultata' : 'Nema dokumenata za uvoz'"
        :description="
          documents.length
            ? 'Promijenite pojam pretrage.'
            : 'Svi dokumenti već su dio ove baze znanja.'
        "
      />
      <div
        v-if="documents.length"
        class="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end"
      >
        <button
          type="button"
          :disabled="importing"
          class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
          @click="requestClose"
        >
          Otkaži
        </button>
        <button
          type="button"
          :disabled="importing || !selectedDocumentIds.length"
          class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          @click="emit('import', selectedDocumentIds)"
        >
          <span
            v-if="importing"
            class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
          />
          Uvezi
        </button>
      </div>
    </div>
  </dialog>
</template>
