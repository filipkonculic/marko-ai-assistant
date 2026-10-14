import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import { listGroups } from '../../groups/services/groups'
import type { Group } from '../../groups/types'
import { matchesDocumentSearch } from '../documentSearch'
import { createDocument, listDocuments } from '../services/knowledge'
import type { DocumentPayload, KnowledgeDocument } from '../types'

type ActivityFilter = 'all' | 'active' | 'inactive'

export function useDocumentList() {
  const router = useRouter()
  const documents = ref<KnowledgeDocument[]>([])
  const groups = ref<Group[]>([])
  const loading = ref(true)
  const saving = ref(false)
  const loadError = ref('')
  const saveError = ref('')
  const search = ref('')
  const status = ref<ActivityFilter>('all')
  const createDialog = useTemplateRef<HTMLDialogElement>('createDialog')
  const form = ref<DocumentPayload>(emptyForm())

  const filteredDocuments = computed(() =>
    documents.value.filter((document) => {
      if (status.value === 'active' && !document.is_active) return false
      if (status.value === 'inactive' && document.is_active) return false
      return matchesDocumentSearch(document, search.value)
    }),
  )
  const pagination = usePagination(filteredDocuments)
  watch([search, status], pagination.resetPage)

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

  return {
    documents,
    groups,
    loading,
    saving,
    loadError,
    saveError,
    search,
    status,
    form,
    filteredDocuments,
    pagination,
    load,
    openCreateDialog,
    closeCreateDialog,
    submit,
  }
}

export const documentStatusOptions = [
  { value: 'all', label: 'Svi' },
  { value: 'active', label: 'Aktivni' },
  { value: 'inactive', label: 'Neaktivni' },
] as const

export const documentDateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

function emptyForm(): DocumentPayload {
  return { title: '', description: '', is_active: true, allowed_group_ids: [] }
}
