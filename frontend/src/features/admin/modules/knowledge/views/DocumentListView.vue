<script setup lang="ts">
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import AppDeleteDialog from '../../../../../components/ui/AppDeleteDialog.vue'
import AppPagination from '../../../../../components/ui/AppPagination.vue'
import AdminLoadingState from '../../../components/AdminLoadingState.vue'
import AdminGroupSummary from '../../../components/AdminGroupSummary.vue'
import DocumentForm from '../components/DocumentForm.vue'
import {
  documentDateFormatter as dateFormatter,
  useDocumentList,
} from '../composables/useDocumentList'

const {
  documents,
  groups,
  loading,
  saving,
  loadError,
  saveError,
  selectedDocument,
  deleting,
  deleteError,
  search,
  form,
  filteredDocuments,
  pagination,
  load,
  openCreateDialog,
  closeCreateDialog,
  openDeleteDialog,
  closeDeleteDialog,
  remove,
  submit,
} = useDocumentList()
</script>

<template>
  <div>
    <header
      class="flex flex-col gap-5 border-b border-border-subtle pb-7 sm:flex-row sm:items-end sm:justify-between"
    >
      <div>
        <h1 class="font-editorial text-headline-lg text-primary">Dokumenti</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte dokumentima, pravima pristupa i verzijama dokumenata.
        </p>
      </div>
      <button
        type="button"
        class="inline-flex min-h-11 shrink-0 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover"
        @click="openCreateDialog"
      >
        <AppIcon name="plus" class="size-[18px]" />
        Novi dokument
      </button>
    </header>

    <section aria-label="Pregled dokumenata" class="mt-7">
      <div class="grid gap-4 sm:grid-cols-3">
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Ukupno dokumenata</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">{{ documents.length }}</p>
        </div>
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Dokumenti bez dodijeljenih grupa</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ documents.filter((document) => !document.allowed_groups.length).length }}
          </p>
          <p class="mt-1 text-code-sm text-secondary">Dostupni samo administratorima</p>
        </div>
      </div>

      <div class="mt-6">
        <label v-if="documents.length" class="relative block">
          <span class="sr-only">Pretraži dokumente</span>
          <AppIcon
            name="search"
            class="pointer-events-none absolute top-1/2 left-3 size-[18px] -translate-y-1/2 text-secondary"
          />
          <input
            v-model="search"
            type="search"
            placeholder="Pretraži po nazivu, opisu ili grupi"
            class="min-h-11 w-full rounded-control border border-border-subtle bg-surface pl-10 pr-4 text-body-md text-primary focus:border-secondary/50 focus:ring-2 focus:ring-border-subtle focus-visible:outline-none"
          />
        </label>
      </div>

      <AdminLoadingState v-if="loading" label="Učitavanje dokumenata…" />
      <div
        v-else-if="loadError"
        role="alert"
        class="mt-6 rounded-card bg-error-container p-5 text-body-md text-on-error-container"
      >
        <p>{{ loadError }}</p>
        <button type="button" class="mt-3 text-label-md underline" @click="load">
          Pokušaj ponovo
        </button>
      </div>
      <div
        v-else-if="filteredDocuments.length"
        class="mt-6 overflow-hidden rounded-card border border-border-subtle bg-surface shadow-paper"
      >
        <div class="overflow-x-auto">
          <table class="w-full min-w-[860px] border-collapse text-left">
            <thead
              class="border-b border-border-subtle bg-surface-subtle text-code-sm text-secondary"
            >
              <tr>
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
                <td class="px-5 py-4">
                  <RouterLink
                    :to="{
                      name: 'admin-document-detail',
                      params: { documentId: document.id },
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
                <td class="px-5 py-4 text-right whitespace-nowrap">
                  <div class="inline-flex items-center gap-1">
                    <button
                      type="button"
                      :disabled="deleting"
                      :aria-label="`Obriši dokument ${document.title}`"
                      title="Obriši dokument"
                      class="inline-flex size-9 items-center justify-center rounded-control text-error hover:bg-surface-subtle disabled:opacity-60"
                      @click="openDeleteDialog(document)"
                    >
                      <AppIcon name="trash" class="size-[18px]" />
                    </button>
                    <RouterLink
                      :to="{ name: 'admin-document-detail', params: { documentId: document.id } }"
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
      <div
        v-else
        class="mt-6 rounded-card border border-dashed border-border-prominent p-12 text-center"
      >
        <AppIcon
          :name="documents.length ? 'search' : 'folder-files'"
          class="mx-auto size-8 text-secondary"
        />
        <h2 class="mt-4 text-headline-sm text-primary">
          {{ documents.length ? 'Nema rezultata' : 'Nema dokumenata' }}
        </h2>
        <p class="mt-2 text-body-md text-secondary">
          {{ documents.length ? 'Promijenite pretragu.' : 'Kreirajte prvi dokument.' }}
        </p>
      </div>
    </section>

    <dialog
      ref="createDialog"
      aria-labelledby="create-document-title"
      class="m-auto max-h-[90dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-card border border-border-prominent bg-surface p-0 text-on-surface shadow-paper backdrop:bg-primary/35"
      @click.self="closeCreateDialog"
    >
      <form class="p-6 sm:p-8" @submit.prevent="submit">
        <div class="flex items-start justify-between gap-4">
          <div>
            <h2 id="create-document-title" class="font-editorial text-headline-lg text-primary">
              Novi dokument
            </h2>
            <p class="mt-2 text-body-md text-secondary">
              Unesite podatke dokumenta i odredite pristup dokumentu.
            </p>
          </div>
          <button
            type="button"
            aria-label="Zatvori"
            class="flex size-10 shrink-0 items-center justify-center rounded-control text-secondary hover:bg-interactive-hover"
            @click="closeCreateDialog"
          >
            <AppIcon name="close" class="size-5" />
          </button>
        </div>
        <DocumentForm v-model="form" :groups="groups" :disabled="saving" class="mt-7" />
        <p v-if="saveError" role="alert" class="mt-5 text-body-md text-error">{{ saveError }}</p>
        <div class="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            type="button"
            :disabled="saving"
            class="min-h-11 rounded-full border border-border-prominent px-5 text-label-md text-primary hover:bg-interactive-hover disabled:opacity-60"
            @click="closeCreateDialog"
          >
            Otkaži
          </button>
          <button
            type="submit"
            :disabled="saving || !form.title"
            class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-wait disabled:opacity-60"
          >
            <span
              v-if="saving"
              class="size-4 animate-spin rounded-full border-2 border-current border-r-transparent"
            />
            {{ saving ? 'Kreiranje…' : 'Kreiraj dokument' }}
          </button>
        </div>
      </form>
    </dialog>

    <AppDeleteDialog
      id="delete-document"
      ref="deleteDialog"
      title="Obriši dokument?"
      description="Dokument će biti obrisan. Prvo ga uklonite iz baza znanja svih funkcionalnosti koje ga koriste."
      :subject="selectedDocument?.title || ''"
      :busy="deleting"
      :error="deleteError"
      @close="closeDeleteDialog"
      @confirm="remove"
    />
  </div>
</template>
