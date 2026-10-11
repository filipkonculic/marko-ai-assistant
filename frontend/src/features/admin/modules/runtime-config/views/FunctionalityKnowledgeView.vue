<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import AppIcon from '../../../../../components/ui/AppIcon.vue'
import { errorMessage } from '../../../../../services/http'
import {
  addExistingDocumentsToFunctionality,
  listDocuments,
  listFunctionalityDocumentMemberships,
  removeDocumentsFromFunctionality,
} from '../../knowledge/services/knowledge'
import type { DocumentMembership, KnowledgeDocument } from '../../knowledge/types'
import FunctionalityDocumentTable from '../components/FunctionalityDocumentTable.vue'
import KnowledgeImportDialog from '../components/KnowledgeImportDialog.vue'
import type { Functionality } from '../types'

const props = defineProps<{ functionality: Functionality }>()
const memberships = ref<DocumentMembership[]>([])
const loading = ref(true)
const loadError = ref('')
const availableDocuments = ref<KnowledgeDocument[]>([])
const importing = ref(false)
const importError = ref('')
const removing = ref(false)
const removeError = ref('')
const importDialog = ref<InstanceType<typeof KnowledgeImportDialog> | null>(null)
const knowledgeConfigured = computed(
  () =>
    props.functionality.active_revision_id !== null &&
    props.functionality.knowledge_base_id !== null,
)

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    memberships.value = await listFunctionalityDocumentMemberships(props.functionality.code)
  } catch (error) {
    loadError.value = errorMessage(error)
  } finally {
    loading.value = false
  }
}

async function openImportDialog() {
  loadError.value = ''
  importError.value = ''
  try {
    const allDocuments = await listDocuments()
    const memberDocumentIds = new Set(memberships.value.map((membership) => membership.document_id))
    availableDocuments.value = allDocuments.filter(
      (document) =>
        document.is_active &&
        document.active_version_id !== null &&
        !memberDocumentIds.has(document.id),
    )
    importDialog.value?.showModal()
  } catch (error) {
    loadError.value = errorMessage(error)
  }
}

async function importDocuments(documentIds: number[]) {
  if (!documentIds.length || importing.value) return
  importing.value = true
  importError.value = ''
  try {
    await addExistingDocumentsToFunctionality(documentIds, props.functionality.code)
    importDialog.value?.close()
    await load()
  } catch (error) {
    importError.value = errorMessage(error)
  } finally {
    importing.value = false
  }
}

async function removeDocuments(documentIds: number[]) {
  if (removing.value || !knowledgeConfigured.value || !documentIds.length) return
  removing.value = true
  removeError.value = ''
  try {
    await removeDocumentsFromFunctionality(documentIds, props.functionality.code)
    await load()
  } catch (error) {
    removeError.value = errorMessage(error)
  } finally {
    removing.value = false
  }
}

watch(() => props.functionality.code, load)
onMounted(load)
</script>

<template>
  <section class="mt-7">
    <div
      v-if="!knowledgeConfigured"
      class="mb-6 rounded-card bg-secondary-container p-5 text-body-md text-primary"
    >
      Aktivirajte konfiguraciju funkcionalnosti prije upravljanja dokumentima baze znanja.
    </div>
    <div class="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h2 class="font-editorial text-headline-lg text-primary">Baza znanja</h2>
        <p class="mt-2 max-w-reading text-body-md text-secondary">
          Upravljajte dokumentima koji čine bazu znanja funkcionalnosti.
        </p>
      </div>
      <button
        type="button"
        :disabled="!knowledgeConfigured || removing"
        class="inline-flex min-h-11 items-center justify-center gap-2 rounded-full bg-primary-container px-5 text-label-md text-on-primary hover:bg-primary-hover disabled:cursor-not-allowed disabled:opacity-60"
        @click="openImportDialog"
      >
        <AppIcon name="import" class="size-[18px]" /> Uvezi dokumente
      </button>
    </div>

    <FunctionalityDocumentTable
      :memberships="memberships"
      :functionality-code="functionality.code"
      :loading="loading"
      :load-error="loadError"
      :knowledge-configured="knowledgeConfigured"
      :removing="removing"
      :remove-error="removeError"
      @retry="load"
      @remove="removeDocuments"
    />
    <KnowledgeImportDialog
      ref="importDialog"
      :documents="availableDocuments"
      :importing="importing"
      :error="importError"
      @import="importDocuments"
    />
  </section>
</template>
