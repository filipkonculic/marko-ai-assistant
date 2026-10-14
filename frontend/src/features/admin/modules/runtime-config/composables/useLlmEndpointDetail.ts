import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorMessage } from '../../../../../services/http'
import { checkLlmEndpoint, getLlmEndpoint, updateLlmEndpoint } from '../services/runtimeConfig'
import type { LlmEndpoint, LlmEndpointPayload } from '../types'

function emptyForm(): LlmEndpointPayload & { api_key: string } {
  return { name: '', base_url: '', api_key: '', is_active: true }
}

export function useLlmEndpointDetail() {
  const route = useRoute()
  const router = useRouter()
  const endpointId = computed(() => Number(route.params.endpointId))
  const endpoint = ref<LlmEndpoint | null>(null)
  const form = ref<LlmEndpointPayload & { api_key: string }>(emptyForm())
  const loading = ref(true)
  const saving = ref(false)
  const checking = ref(false)
  const loadError = ref('')
  const formError = ref('')
  const formSuccess = ref('')
  const checkError = ref('')
  const statusLabel = computed(() => {
    if (endpoint.value?.last_check_status === 'available') return 'Dostupan'
    if (endpoint.value?.last_check_status === 'unavailable') return 'Nedostupan'
    return 'Nije provjeren'
  })

  function setForm(value: LlmEndpoint) {
    form.value = {
      name: value.name,
      base_url: value.base_url,
      api_key: '',
      is_active: value.is_active,
    }
  }

  async function load() {
    if (!Number.isInteger(endpointId.value) || endpointId.value < 1) {
      await router.replace({ name: 'admin-llm-endpoints' })
      return
    }
    loading.value = true
    loadError.value = ''
    try {
      endpoint.value = await getLlmEndpoint(endpointId.value)
      setForm(endpoint.value)
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  async function save() {
    if (!form.value.name || !form.value.base_url || saving.value) return
    saving.value = true
    formError.value = ''
    formSuccess.value = ''
    try {
      const payload: LlmEndpointPayload = {
        name: form.value.name,
        base_url: form.value.base_url,
        is_active: form.value.is_active,
        ...(form.value.api_key ? { api_key: form.value.api_key } : {}),
      }
      endpoint.value = await updateLlmEndpoint(endpointId.value, payload)
      setForm(endpoint.value)
      formSuccess.value = 'Izmjene su sačuvane.'
    } catch (error) {
      formError.value = errorMessage(error)
    } finally {
      saving.value = false
    }
  }

  async function check() {
    if (checking.value) return
    checking.value = true
    checkError.value = ''
    try {
      await checkLlmEndpoint(endpointId.value)
      endpoint.value = await getLlmEndpoint(endpointId.value)
    } catch (error) {
      checkError.value = errorMessage(error)
    } finally {
      checking.value = false
    }
  }

  onMounted(load)

  return {
    endpoint,
    form,
    loading,
    saving,
    checking,
    loadError,
    formError,
    formSuccess,
    checkError,
    statusLabel,
    load,
    save,
    check,
  }
}
