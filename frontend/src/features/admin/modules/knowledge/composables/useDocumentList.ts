import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppDeleteDialog from '../../../../../components/ui/AppDeleteDialog.vue'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import { listGroups } from '../../groups/services/groups'
import type { Group } from '../../groups/types'
import { matchesDocumentSearch } from '../documentSearch'
import { createDocument, deleteDocument, listDocuments } from '../services/knowledge'
import type { DocumentPayload, KnowledgeDocument } from '../types'

export function useDocumentList() {
  const router = useRouter()
  const documents = ref<KnowledgeDocument[]>([])
  const groups = ref<Group[]>([])
  const loading = ref(true)
  const saving = ref(false)
  const loadError = ref('')
  const saveError = ref('')
  const search = ref('')
  const createDialog = useTemplateRef<HTMLDialogElement>('createDialog')
  const deleteDialog = useTemplateRef<InstanceType<typeof AppDeleteDialog>>('deleteDialog')
  const selectedDocument = ref<KnowledgeDocument | null>(null)
  const deleting = ref(false)
  const deleteError = ref('')
  const form = ref<DocumentPayload>(emptyForm())

  const filteredDocuments = computed(() =>
    documents.value.filter((document) => matchesDocumentSearch(document, search.value)),
  )
  const pagination = usePagination(filteredDocuments)
  watch(search, pagination.resetPage)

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

  function openDeleteDialog(document: KnowledgeDocument) {
    selectedDocument.value = document
    deleteError.value = ''
    deleteDialog.value?.showModal()
  }

  function closeDeleteDialog() {
    if (deleting.value) return
    deleteDialog.value?.close()
    selectedDocument.value = null
    deleteError.value = ''
  }

  async function remove() {
    if (!selectedDocument.value || deleting.value) return
    deleting.value = true
    deleteError.value = ''
    try {
      const documentId = selectedDocument.value.id
      await deleteDocument(documentId)
      documents.value = documents.value.filter((document) => document.id !== documentId)
      deleteDialog.value?.close()
      selectedDocument.value = null
    } catch (error) {
      deleteError.value = errorMessage(error)
    } finally {
      deleting.value = false
    }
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

  return {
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
  }
}

export const documentDateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

function emptyForm(): DocumentPayload {
  return { title: '', description: '', allowed_group_ids: [] }
}
