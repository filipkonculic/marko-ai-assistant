import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorMessage } from '../../../../../services/http'
import { getGroup, updateGroup } from '../services/groups'
import type { Group, GroupPayload } from '../types'

export function useGroupDetail() {
  const route = useRoute()
  const router = useRouter()
  const groupId = computed(() => Number(route.params.groupId))
  const group = ref<Group | null>(null)
  const form = ref<GroupPayload>({ name: '' })
  const loading = ref(true)
  const saving = ref(false)
  const loadError = ref('')
  const formError = ref('')
  const formSuccess = ref('')

  async function load() {
    if (!Number.isInteger(groupId.value) || groupId.value < 1) {
      await router.replace({ name: 'admin-groups' })
      return
    }
    loading.value = true
    loadError.value = ''
    try {
      group.value = await getGroup(groupId.value)
      form.value = { name: group.value.name }
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  async function save() {
    if (!form.value.name || saving.value) return
    saving.value = true
    formError.value = ''
    formSuccess.value = ''
    try {
      group.value = await updateGroup(groupId.value, form.value)
      form.value = { name: group.value.name }
      formSuccess.value = 'Izmjene su sačuvane.'
    } catch (error) {
      formError.value = errorMessage(error)
    } finally {
      saving.value = false
    }
  }

  onMounted(load)
  return { group, form, loading, saving, loadError, formError, formSuccess, load, save }
}
