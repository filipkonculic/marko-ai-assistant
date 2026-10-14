import { computed, onMounted, ref } from 'vue'
import { errorMessage } from '../../../../../services/http'
import { listFunctionalities } from '../services/runtimeConfig'
import type { Functionality } from '../types'

export function useFunctionalityList() {
  const functionalities = ref<Functionality[]>([])
  const loading = ref(true)
  const loadError = ref('')
  const search = ref('')
  const filteredFunctionalities = computed(() => {
    const query = search.value.trim().toLocaleLowerCase('sr-Latn')
    if (!query) return functionalities.value
    return functionalities.value.filter((item) =>
      [item.name, item.code, item.description]
        .join(' ')
        .toLocaleLowerCase('sr-Latn')
        .includes(query),
    )
  })

  async function load() {
    loading.value = true
    loadError.value = ''
    try {
      functionalities.value = await listFunctionalities()
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  onMounted(load)
  return { functionalities, loading, loadError, search, filteredFunctionalities, load }
}
