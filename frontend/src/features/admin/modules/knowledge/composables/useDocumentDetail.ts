import { computed, onMounted, ref, useTemplateRef } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorMessage } from '../../../../../services/http'
import { listGroups } from '../../groups/services/groups'
import type { Group } from '../../groups/types'
import {
  activateDocumentVersion,
  getDocument,
  listDocumentVersions,
  updateDocument,
  uploadDocumentVersion,
} from '../services/knowledge'
import type { DocumentPayload, DocumentVersion, KnowledgeDocument } from '../types'

function emptyDocumentForm(): DocumentPayload {
  return { title: '', description: '', is_active: true, allowed_group_ids: [] }
}

function documentForm(document: KnowledgeDocument): DocumentPayload {
  return {
    title: document.title,
    description: document.description,
    is_active: document.is_active,
    allowed_group_ids: document.allowed_groups.map((group) => group.id),
  }
}

export function useDocumentDetail() {
  const route = useRoute()
  const router = useRouter()
  const documentId = computed(() => Number(route.params.documentId))
  const functionalityCode = computed(() => {
    const value = route.query.functionality
    return typeof value === 'string' && value ? value : null
  })
  const document = ref<KnowledgeDocument | null>(null)
  const groups = ref<Group[]>([])
  const versions = ref<DocumentVersion[]>([])
  const form = ref<DocumentPayload>(emptyDocumentForm())
  const selectedFile = ref<File | null>(null)
  const fileInput = useTemplateRef<HTMLInputElement>('fileInput')
  const loading = ref(true)
  const saving = ref(false)
  const uploading = ref(false)
  const activatingId = ref<number | null>(null)
  const loadError = ref('')
  const formError = ref('')
  const formSuccess = ref('')
  const versionError = ref('')

  async function load() {
    if (!Number.isInteger(documentId.value) || documentId.value < 1) {
      await router.replace({ name: 'admin-documents' })
      return
    }
    loading.value = true
    loadError.value = ''
    try {
      const [documentValue, groupValues, versionValues] = await Promise.all([
        getDocument(documentId.value),
        listGroups(),
        listDocumentVersions(documentId.value),
      ])
      document.value = documentValue
      groups.value = groupValues
      versions.value = versionValues
      form.value = documentForm(documentValue)
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  async function save() {
    if (!form.value.title || saving.value) return
    saving.value = true
    formError.value = ''
    formSuccess.value = ''
    try {
      document.value = await updateDocument(documentId.value, form.value)
      form.value = documentForm(document.value)
      formSuccess.value = 'Izmjene su sačuvane.'
    } catch (error) {
      formError.value = errorMessage(error)
    } finally {
      saving.value = false
    }
  }

  function chooseFile(event: Event) {
    selectedFile.value = (event.target as HTMLInputElement).files?.[0] ?? null
    versionError.value = ''
  }

  async function upload() {
    if (!selectedFile.value || uploading.value) return
    uploading.value = true
    versionError.value = ''
    try {
      await uploadDocumentVersion(documentId.value, selectedFile.value)
      versions.value = await listDocumentVersions(documentId.value)
      selectedFile.value = null
      if (fileInput.value) fileInput.value.value = ''
    } catch (error) {
      versionError.value = errorMessage(error)
    } finally {
      uploading.value = false
    }
  }

  async function activateVersion(version: DocumentVersion) {
    if (activatingId.value !== null) return
    activatingId.value = version.id
    versionError.value = ''
    try {
      await activateDocumentVersion(version.id)
      versions.value = await listDocumentVersions(documentId.value)
    } catch (error) {
      versionError.value = errorMessage(error)
      versions.value = await listDocumentVersions(documentId.value).catch(() => versions.value)
    } finally {
      activatingId.value = null
    }
  }

  onMounted(load)
  return {
    functionalityCode,
    document,
    groups,
    versions,
    form,
    selectedFile,
    loading,
    saving,
    uploading,
    activatingId,
    loadError,
    formError,
    formSuccess,
    versionError,
    load,
    save,
    chooseFile,
    upload,
    activateVersion,
  }
}
