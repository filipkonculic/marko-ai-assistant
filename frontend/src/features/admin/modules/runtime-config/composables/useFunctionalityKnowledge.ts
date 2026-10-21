import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { errorMessage } from '../../../../../services/http'
import {
  addExistingDocumentsToFunctionality,
  listDocuments,
  listFunctionalityDocumentMemberships,
  removeDocumentsFromFunctionality,
} from '../../knowledge/services/knowledge'
import type { DocumentMembership, KnowledgeDocument } from '../../knowledge/types'
import KnowledgeImportDialog from '../components/KnowledgeImportDialog.vue'
import KnowledgeRemoveDialog from '../components/KnowledgeRemoveDialog.vue'
import type { Functionality } from '../types'

export function useFunctionalityKnowledge(props: Readonly<{ functionality: Functionality }>) {
  const memberships = ref<DocumentMembership[]>([])
  const loading = ref(true)
  const loadError = ref('')
  const availableDocuments = ref<KnowledgeDocument[]>([])
  const importing = ref(false)
  const importError = ref('')
  const removing = ref(false)
  const removeError = ref('')
  const documentsPendingRemoval = ref<KnowledgeDocument[]>([])
  const importDialog = useTemplateRef<InstanceType<typeof KnowledgeImportDialog>>('importDialog')
  const removeDialog = useTemplateRef<InstanceType<typeof KnowledgeRemoveDialog>>('removeDialog')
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
      const memberDocumentIds = new Set(memberships.value.map(({ document_id }) => document_id))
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

  function openRemoveDialog(documentIds: number[]) {
    if (!knowledgeConfigured.value || removing.value || !documentIds.length) return
    const selectedIds = new Set(documentIds)
    documentsPendingRemoval.value = memberships.value
      .map(({ document }) => document)
      .filter(({ id }) => selectedIds.has(id))
    removeError.value = ''
    removeDialog.value?.showModal()
  }

  async function removeDocuments() {
    const documentIds = documentsPendingRemoval.value.map(({ id }) => id)
    if (removing.value || !knowledgeConfigured.value || !documentIds.length) return
    removing.value = true
    removeError.value = ''
    try {
      await removeDocumentsFromFunctionality(documentIds, props.functionality.code)
      removeDialog.value?.close()
      documentsPendingRemoval.value = []
      await load()
    } catch (error) {
      removeError.value = errorMessage(error)
    } finally {
      removing.value = false
    }
  }

  watch(() => props.functionality.code, load)
  onMounted(load)
  return {
    memberships,
    loading,
    loadError,
    availableDocuments,
    importing,
    importError,
    removing,
    removeError,
    documentsPendingRemoval,
    knowledgeConfigured,
    load,
    openImportDialog,
    importDocuments,
    openRemoveDialog,
    removeDocuments,
  }
}
