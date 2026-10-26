import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppDeleteDialog from '../../../../../components/ui/AppDeleteDialog.vue'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import { createGroup, deleteGroup, listGroups } from '../services/groups'
import type { Group, GroupPayload } from '../types'

export function useGroupList() {
  const router = useRouter()
  const groups = ref<Group[]>([])
  const loading = ref(true)
  const saving = ref(false)
  const loadError = ref('')
  const saveError = ref('')
  const search = ref('')
  const createDialog = useTemplateRef<HTMLDialogElement>('createDialog')
  const deleteDialog = useTemplateRef<InstanceType<typeof AppDeleteDialog>>('deleteDialog')
  const selectedGroup = ref<Group | null>(null)
  const deleting = ref(false)
  const deleteError = ref('')
  const form = ref<GroupPayload>({ name: '' })
  const filteredGroups = computed(() => {
    const query = search.value.trim().toLocaleLowerCase('sr-Latn')
    return query
      ? groups.value.filter((group) => group.name.toLocaleLowerCase('sr-Latn').includes(query))
      : groups.value
  })
  const pagination = usePagination(filteredGroups)
  watch(search, pagination.resetPage)

  async function load() {
    loading.value = true
    loadError.value = ''
    try {
      groups.value = await listGroups()
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }
  function openCreateDialog() {
    form.value = { name: '' }
    saveError.value = ''
    createDialog.value?.showModal()
  }
  function closeCreateDialog() {
    if (!saving.value) createDialog.value?.close()
  }
  function openDeleteDialog(group: Group) {
    selectedGroup.value = group
    deleteError.value = ''
    deleteDialog.value?.showModal()
  }
  function closeDeleteDialog() {
    if (deleting.value) return
    deleteDialog.value?.close()
    selectedGroup.value = null
    deleteError.value = ''
  }
  async function remove() {
    if (!selectedGroup.value || deleting.value) return
    deleting.value = true
    deleteError.value = ''
    try {
      const groupId = selectedGroup.value.id
      await deleteGroup(groupId)
      groups.value = groups.value.filter((group) => group.id !== groupId)
      deleteDialog.value?.close()
      selectedGroup.value = null
    } catch (error) {
      deleteError.value = errorMessage(error)
    } finally {
      deleting.value = false
    }
  }
  async function submit() {
    if (!form.value.name || saving.value) return
    saving.value = true
    saveError.value = ''
    try {
      const group = await createGroup(form.value)
      createDialog.value?.close()
      await router.push({ name: 'admin-group-detail', params: { groupId: group.id } })
    } catch (error) {
      saveError.value = errorMessage(error)
    } finally {
      saving.value = false
    }
  }
  onMounted(load)
  return {
    groups,
    loading,
    saving,
    loadError,
    saveError,
    selectedGroup,
    deleting,
    deleteError,
    search,
    form,
    filteredGroups,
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
