import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { errorMessage } from '../../../../../services/http'
import { getFunctionality } from '../services/runtimeConfig'
import type { Functionality } from '../types'

export const functionalityTabs = [
  { label: 'Konfiguracija', routeName: 'admin-functionality-configurations' },
  { label: 'Baza znanja', routeName: 'admin-functionality-knowledge' },
] as const

export function useFunctionalityLayout() {
  const route = useRoute()
  const functionalityCode = computed(() => String(route.params.functionalityCode ?? ''))
  const functionality = ref<Functionality | null>(null)
  const loading = ref(true)
  const loadError = ref('')
  const isActiveTab = (routeName: string) => route.name === routeName

  async function fetchFunctionality() {
    functionality.value = await getFunctionality(functionalityCode.value)
  }
  async function load() {
    loading.value = true
    loadError.value = ''
    try {
      await fetchFunctionality()
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }
  async function refresh() {
    loadError.value = ''
    try {
      await fetchFunctionality()
    } catch (error) {
      loadError.value = errorMessage(error)
    }
  }

  watch(functionalityCode, load)
  onMounted(load)
  return {
    functionalityCode,
    functionality,
    loading,
    loadError,
    tabs: functionalityTabs,
    isActiveTab,
    load,
    refresh,
  }
}
