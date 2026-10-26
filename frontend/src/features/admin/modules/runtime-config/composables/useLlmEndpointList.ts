import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { usePagination } from '../../../../../composables/usePagination'
import AppDeleteDialog from '../../../../../components/ui/AppDeleteDialog.vue'
import { errorMessage } from '../../../../../services/http'
import {
  checkLlmEndpoint,
  createLlmEndpoint,
  deleteLlmEndpoint,
  listLlmEndpoints,
} from '../services/runtimeConfig'
import type { LlmEndpoint, LlmEndpointPayload } from '../types'

function emptyForm(): LlmEndpointPayload & { api_key: string } {
  return { name: '', base_url: '', api_key: '' }
}

export function useLlmEndpointList() {
  const endpoints = ref<LlmEndpoint[]>([])
  const loading = ref(true)
  const busyId = ref<number | null>(null)
  const error = ref('')
  const dialog = useTemplateRef<HTMLDialogElement>('dialog')
  const deleteDialog = useTemplateRef<InstanceType<typeof AppDeleteDialog>>('deleteDialog')
  const selectedEndpoint = ref<LlmEndpoint | null>(null)
  const deleting = ref(false)
  const deleteError = ref('')
  const form = ref<LlmEndpointPayload & { api_key: string }>(emptyForm())
  const search = ref('')
  const filteredEndpoints = computed(() => {
    const query = search.value.trim().toLocaleLowerCase('sr-Latn')
    return query
      ? endpoints.value.filter((endpoint) =>
          [endpoint.name, endpoint.base_url].join(' ').toLocaleLowerCase('sr-Latn').includes(query),
        )
      : endpoints.value
  })
  const pagination = usePagination(filteredEndpoints)

  async function load() {
    loading.value = true
    error.value = ''
    try {
      endpoints.value = await listLlmEndpoints()
    } catch (loadError) {
      error.value = errorMessage(loadError)
    } finally {
      loading.value = false
    }
  }

  function openCreate() {
    form.value = emptyForm()
    dialog.value?.showModal()
  }

  function closeDialog() {
    if (busyId.value === null) dialog.value?.close()
  }

  function openDeleteDialog(endpoint: LlmEndpoint) {
    selectedEndpoint.value = endpoint
    deleteError.value = ''
    deleteDialog.value?.showModal()
  }

  function closeDeleteDialog() {
    if (deleting.value) return
    deleteDialog.value?.close()
    selectedEndpoint.value = null
    deleteError.value = ''
  }

  async function remove() {
    if (!selectedEndpoint.value || deleting.value) return
    deleting.value = true
    deleteError.value = ''
    try {
      const endpointId = selectedEndpoint.value.id
      await deleteLlmEndpoint(endpointId)
      endpoints.value = endpoints.value.filter((endpoint) => endpoint.id !== endpointId)
      deleteDialog.value?.close()
      selectedEndpoint.value = null
    } catch (deleteFailure) {
      deleteError.value = errorMessage(deleteFailure)
    } finally {
      deleting.value = false
    }
  }

  async function save() {
    if (!form.value.name || !form.value.base_url || busyId.value !== null) return
    busyId.value = 0
    error.value = ''
    try {
      const payload: LlmEndpointPayload = {
        name: form.value.name,
        base_url: form.value.base_url,
        ...(form.value.api_key ? { api_key: form.value.api_key } : {}),
      }
      await createLlmEndpoint(payload)
      dialog.value?.close()
      await load()
    } catch (saveError) {
      error.value = errorMessage(saveError)
    } finally {
      busyId.value = null
    }
  }

  async function check(endpoint: LlmEndpoint) {
    busyId.value = endpoint.id
    error.value = ''
    try {
      await checkLlmEndpoint(endpoint.id)
      await load()
    } catch (checkError) {
      error.value = errorMessage(checkError)
    } finally {
      busyId.value = null
    }
  }

  watch(search, pagination.resetPage)
  onMounted(load)

  return {
    endpoints,
    loading,
    busyId,
    error,
    selectedEndpoint,
    deleting,
    deleteError,
    form,
    search,
    filteredEndpoints,
    pagination,
    load,
    openCreate,
    closeDialog,
    openDeleteDialog,
    closeDeleteDialog,
    remove,
    save,
    check,
  }
}
