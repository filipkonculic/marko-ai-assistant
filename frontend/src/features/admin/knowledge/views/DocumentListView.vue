<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppIcon from '../../../../components/ui/AppIcon.vue'
import { errorMessage } from '../../../../services/http'
import DocumentForm from '../components/DocumentForm.vue'
import { createDocument, listDocuments, listGroups } from '../services/knowledge'
import type { DocumentPayload, Group, KnowledgeDocument } from '../types'

const router = useRouter()
const documents = ref<KnowledgeDocument[]>([])
const groups = ref<Group[]>([])
const loading = ref(true)
const saving = ref(false)
const loadError = ref('')
const saveError = ref('')
const search = ref('')
const status = ref<'all' | 'active' | 'inactive'>('all')
const statusOptions = [
  { value: 'all', label: 'Svi' },
  { value: 'active', label: 'Aktivni' },
  { value: 'inactive', label: 'Neaktivni' },
] as const
const createDialog = ref<HTMLDialogElement | null>(null)
const form = ref<DocumentPayload>(emptyForm())

const filteredDocuments = computed(() => {
  const query = search.value.trim().toLocaleLowerCase('sr-Latn')
  return documents.value.filter((document) => {
    if (status.value === 'active' && !document.is_active) return false
    if (status.value === 'inactive' && document.is_active) return false
    if (!query) return true
    return [
      document.title,
      document.description,
      ...document.allowed_groups.map((group) => group.name),
    ]
      .join(' ')
      .toLocaleLowerCase('sr-Latn')
      .includes(query)
  })
})

const dateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
})

function emptyForm(): DocumentPayload {
  return { title: '', description: '', is_active: true, allowed_group_ids: [] }
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    ;[documents.value, groups.value] = await Promise.all([listDocuments(), listGroups()])
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}

function openCreateDialog() {
  form.value = emptyForm()
  saveError.value = ''
  createDialog.value?.showModal()
}

function closeCreateDialog() {
  if (!saving.value) createDialog.value?.close()
}

async function submit() {
  if (!form.value.title || saving.value) return
  saving.value = true
  saveError.value = ''
  try {
    const document = await createDocument(form.value)
    createDialog.value?.close()
    await router.push({ name: 'admin-document-detail', params: { documentId: document.id } })
  } catch (error) {
    saveError.value = errorMessage(error)
  } finally {
    saving.value = false
  }
}

onMounted(load)
</script>

<template>
  <div>
    <header
      class="flex flex-col gap-5 border-b border-border-subtle pb-7 sm:flex-row sm:items-end sm:justify-between"
    >
      <div>
        <h1 class="font-editorial text-headline-lg text-primary">Baza znanja</h1>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte dokumentima, pravima pristupa i verzijama koje Dane koristi za odgovore.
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
          <p class="text-label-md text-secondary">Aktivni dokumenti</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ documents.filter((document) => document.is_active).length }}
          </p>
        </div>
        <div class="rounded-card border border-border-subtle bg-surface p-5 shadow-paper">
          <p class="text-label-md text-secondary">Bez dodijeljenih grupa</p>
          <p class="mt-2 font-editorial text-headline-lg text-primary">
            {{ documents.filter((document) => !document.allowed_groups.length).length }}
          </p>
          <p class="mt-1 text-code-sm text-secondary">Dostupno samo administratorima</p>
        </div>
      </div>

      <div class="mt-6 flex flex-col gap-3 sm:flex-row">
        <label class="relative flex-1">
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
        <fieldset
          class="flex min-h-11 shrink-0 items-center rounded-full bg-surface-subtle p-1 text-code-sm"
        >
          <legend class="sr-only">Filtriraj prema aktivnosti</legend>
          <label
            v-for="option in statusOptions"
            :key="option.value"
            class="relative cursor-pointer rounded-full px-3 py-2 text-secondary hover:text-primary has-[:checked]:bg-surface has-[:checked]:text-primary has-[:checked]:shadow-sm has-[:focus-visible]:outline-2"
          >
            <input
              v-model="status"
              type="radio"
              name="document-status"
              :value="option.value"
              class="sr-only"
            />
            {{ option.label }}
          </label>
        </fieldset>
      </div>

      <div v-if="loading" role="status" class="py-16 text-center text-body-md text-secondary">
        <span
          class="mx-auto mb-3 block size-6 animate-spin rounded-full border-2 border-border-prominent border-t-primary"
        />
        Učitavanje dokumenata…
      </div>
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
      <div v-else-if="filteredDocuments.length" class="mt-6 grid gap-3">
        <RouterLink
          v-for="document in filteredDocuments"
          :key="document.id"
          :to="{ name: 'admin-document-detail', params: { documentId: document.id } }"
          class="group grid gap-4 rounded-card border border-border-subtle bg-surface p-5 shadow-paper transition-colors hover:border-border-prominent sm:grid-cols-[minmax(0,1fr)_auto] sm:items-center"
        >
          <div class="flex min-w-0 gap-4">
            <span
              class="flex size-10 shrink-0 items-center justify-center rounded-control bg-surface-subtle text-secondary"
            >
              <AppIcon name="docx" class="size-6" />
            </span>
            <div class="min-w-0">
              <div class="flex flex-wrap items-center gap-2">
                <h2 class="text-headline-sm text-primary">{{ document.title }}</h2>
                <span
                  :class="
                    document.is_active
                      ? 'bg-emerald-50 text-emerald-800'
                      : 'bg-surface-subtle text-secondary'
                  "
                  class="rounded-full px-2 py-0.5 text-code-sm"
                >
                  {{ document.is_active ? 'Aktivan' : 'Neaktivan' }}
                </span>
              </div>
              <p v-if="document.description" class="mt-1 line-clamp-2 text-body-md text-secondary">
                {{ document.description }}
              </p>
              <div class="mt-3 flex flex-wrap gap-2">
                <span
                  v-for="group in document.allowed_groups"
                  :key="group.id"
                  class="rounded-full bg-secondary-container px-2.5 py-1 text-code-sm text-primary"
                >
                  {{ group.name }}
                </span>
                <span v-if="!document.allowed_groups.length" class="text-code-sm text-secondary">
                  Samo administratori
                </span>
              </div>
            </div>
          </div>
          <div
            class="flex items-center justify-between gap-4 text-code-sm text-secondary sm:justify-end"
          >
            <span>Ažurirano {{ dateFormatter.format(new Date(document.updated_at)) }}</span>
            <AppIcon name="arrow" class="size-[18px] group-hover:translate-x-0.5" />
          </div>
        </RouterLink>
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
          {{ documents.length ? 'Nema rezultata' : 'Baza znanja je prazna' }}
        </h2>
        <p class="mt-2 text-body-md text-secondary">
          {{
            documents.length
              ? 'Promijenite pretragu ili filter.'
              : 'Kreirajte prvi dokument za Daneta.'
          }}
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
              Prvo definišite dokument i pristup, a zatim dodajte njegovu DOCX verziju.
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
  </div>
</template>
