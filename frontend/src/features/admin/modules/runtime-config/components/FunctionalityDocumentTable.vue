<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import AdminGroupSummary from '../../../components/AdminGroupSummary.vue'
import { usePagination } from '../../../../../composables/usePagination'
import AdminEmptyState from '../../../components/AdminEmptyState.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import type { DocumentMembership } from '../../knowledge/types'

const props = defineProps<{
  memberships: DocumentMembership[]
  functionalityCode: string
  loading: boolean
  loadError: string
  knowledgeConfigured: boolean
  removing: boolean
  removeError: string
}>()

const emit = defineEmits<{
  retry: []
  remove: [documentIds: number[]]
}>()

const search = ref('')
const selectedDocumentIds = ref<number[]>([])
const documents = computed(() => props.memberships.map((membership) => membership.document))
const filteredDocuments = computed(() => {
  const query = search.value.trim().toLocaleLowerCase('sr-Latn')
  return query
    ? documents.value.filter((document) =>
        [
          document.title,
          document.description,
          ...document.allowed_groups.map((group) => group.name),
        ]
          .join(' ')
          .toLocaleLowerCase('sr-Latn')
          .includes(query),
      )
    : documents.value
})
const pagination = usePagination(filteredDocuments)
const allVisibleSelected = computed(
  () =>
    pagination.paginatedItems.value.length > 0 &&
    pagination.paginatedItems.value.every((document) =>
      selectedDocumentIds.value.includes(document.id),
    ),
)
const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

function toggleAllVisible() {
  const visibleIds = new Set(pagination.paginatedItems.value.map((document) => document.id))
  selectedDocumentIds.value = allVisibleSelected.value
    ? selectedDocumentIds.value.filter((id) => !visibleIds.has(id))
    : [...new Set([...selectedDocumentIds.value, ...visibleIds])]
}

watch(search, pagination.resetPage)

watch(
  () => props.functionalityCode,
  () => {
    selectedDocumentIds.value = []
    pagination.resetPage()
  },
)

watch(
  () => props.memberships,
  (memberships) => {
    const memberDocumentIds = new Set(memberships.map((membership) => membership.document_id))
    selectedDocumentIds.value = selectedDocumentIds.value.filter((id) =>
      memberDocumentIds.has(id),
    )
  },
)
</script>

<template>
  <label v-if="documents.length" class="relative mt-6 block">
    <span class="sr-only">Pretraži dokumente</span>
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
  <AdminLoadingState v-if="loading" label="Učitavanje dokumenata…" />
  <div
    v-else-if="loadError"
    role="alert"
    class="mt-6 rounded-card bg-error-container p-5 text-body-md text-on-error-container"
  >
    <p>{{ loadError }}</p>
    <button type="button" class="mt-3 text-label-md underline" @click="emit('retry')">
      Pokušaj ponovo
    </button>
  </div>
  <div
    v-else-if="filteredDocuments.length"
    class="mt-6 overflow-hidden rounded-card border border-border-subtle bg-surface shadow-paper"
  >
    <div class="overflow-x-auto">
      <table class="w-full min-w-[860px] border-collapse text-left">
        <thead class="border-b border-border-subtle bg-surface-subtle text-code-sm text-secondary">
          <tr>
            <th class="w-12 px-5 py-3 font-normal">
              <input
                type="checkbox"
                :checked="allVisibleSelected"
                :disabled="removing || !knowledgeConfigured"
                aria-label="Odaberi sve dokumente"
                class="size-4 accent-primary-container"
                @change="toggleAllVisible"
              />
            </th>
            <th class="px-5 py-3 font-normal">Dokument</th>
            <th class="px-5 py-3 font-normal">Grupe</th>
            <th class="px-5 py-3 font-normal">Ažuriran</th>
            <th class="px-5 py-3 font-normal"><span class="sr-only">Akcije</span></th>
          </tr>
        </thead>
        <tbody class="divide-y divide-border-subtle">
          <tr
            v-for="document in pagination.paginatedItems.value"
            :key="document.id"
            class="group hover:bg-interactive-hover"
          >
            <td class="w-12 px-5 py-4">
              <input
                v-model="selectedDocumentIds"
                type="checkbox"
                :value="document.id"
                :disabled="removing || !knowledgeConfigured"
                :aria-label="`Odaberi dokument ${document.title}`"
                class="size-4 accent-primary-container"
              />
            </td>
            <td class="px-5 py-4">
              <RouterLink
                :to="{
                  name: 'admin-document-detail',
                  params: { documentId: document.id },
                  query: { functionality: functionalityCode },
                }"
                class="flex min-w-0 items-center gap-3"
              >
                <span
                  class="flex size-9 shrink-0 items-center justify-center rounded-full border border-border-subtle bg-surface-subtle text-secondary"
                >
                  <AppIcon name="docx" class="size-5" />
                </span>
                <span class="min-w-0">
                  <span class="block truncate text-label-md text-primary">{{
                    document.title
                  }}</span>
                  <span
                    v-if="document.description"
                    class="mt-0.5 block max-w-md truncate text-code-sm text-secondary"
                  >
                    {{ document.description }}
                  </span>
                </span>
              </RouterLink>
            </td>
            <td class="px-5 py-4 text-code-sm text-secondary">
              <AdminGroupSummary
                :groups="document.allowed_groups"
                empty-label="Samo administratori"
              />
            </td>
            <td class="px-5 py-4 text-code-sm whitespace-nowrap text-secondary">
              {{ dateFormatter.format(new Date(document.updated_at)) }}
            </td>
            <td class="px-5 py-4 text-right">
              <div class="flex justify-end">
                <RouterLink
                  :to="{
                    name: 'admin-document-detail',
                    params: { documentId: document.id },
                    query: { functionality: functionalityCode },
                  }"
                  :aria-label="`Otvori dokument ${document.title}`"
                  class="inline-flex size-9 items-center justify-center rounded-control text-secondary hover:bg-surface-subtle hover:text-primary"
                >
                  <AppIcon name="arrow" class="size-[18px] group-hover:translate-x-0.5" />
                </RouterLink>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <AppPagination
      v-model:page="pagination.page.value"
      :page-count="pagination.pageCount.value"
      :range-start="pagination.rangeStart.value"
      :range-end="pagination.rangeEnd.value"
      :total="pagination.total.value"
    />
  </div>
  <AdminEmptyState
    v-else
    class="mt-6"
    :icon="documents.length ? 'search' : 'open-book'"
    :title="documents.length ? 'Nema rezultata' : 'Nema dokumenata'"
    :description="
      documents.length
        ? 'Promijenite pojam pretrage.'
        : 'Dodajte prvi dokument u bazu znanja funkcionalnosti.'
    "
  />
  <p
    v-if="removeError"
    role="alert"
    class="mt-5 rounded-control bg-error-container p-4 text-body-md text-on-error-container"
  >
    {{ removeError }}
  </p>
  <div v-if="documents.length && !loading && !loadError" class="mt-5 flex justify-end">
    <button
      type="button"
      :disabled="removing || !knowledgeConfigured || !selectedDocumentIds.length"
      class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-not-allowed disabled:opacity-60"
      @click="emit('remove', [...selectedDocumentIds])"
    >
      <span
        v-if="removing"
        class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
      />
      {{ removing ? 'Uklanjanje…' : 'Ukloni dokumente' }}
    </button>
  </div>
</template>
