import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { useRouter } from 'vue-router'
import AppDeleteDialog from '../../../../../components/ui/AppDeleteDialog.vue'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import { useAuthStore } from '../../../../auth/stores/auth'
import { listGroups } from '../../groups/services/groups'
import type { Group } from '../../groups/types'
import { createUser, deleteUser, listUsers } from '../services/users'
import type { AdminUser, UserCreatePayload } from '../types'

function emptyUserForm(): UserCreatePayload {
  return {
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    is_staff: false,
    group_ids: [],
    password: '',
  }
}

function matchesUserSearch(user: AdminUser, search: string): boolean {
  const query = search.trim().toLocaleLowerCase('sr-Latn')
  if (!query) return true
  return [
    user.username,
    user.email,
    user.first_name,
    user.last_name,
    ...user.groups.map((group) => group.name),
  ]
    .join(' ')
    .toLocaleLowerCase('sr-Latn')
    .includes(query)
}

export function useUserList() {
  const auth = useAuthStore()
  const router = useRouter()
  const users = ref<AdminUser[]>([])
  const groups = ref<Group[]>([])
  const loading = ref(true)
  const saving = ref(false)
  const loadError = ref('')
  const saveError = ref('')
  const search = ref('')
  const createDialog = useTemplateRef<HTMLDialogElement>('createDialog')
  const deleteDialog = useTemplateRef<InstanceType<typeof AppDeleteDialog>>('deleteDialog')
  const selectedUser = ref<AdminUser | null>(null)
  const deleting = ref(false)
  const deleteError = ref('')
  const form = ref<UserCreatePayload>(emptyUserForm())

  const filteredUsers = computed(() =>
    users.value.filter((user) => matchesUserSearch(user, search.value)),
  )
  const pagination = usePagination(filteredUsers)
  watch(search, pagination.resetPage)

  async function load() {
    loading.value = true
    loadError.value = ''
    try {
      ;[users.value, groups.value] = await Promise.all([listUsers(), listGroups()])
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  function openCreateDialog() {
    form.value = emptyUserForm()
    saveError.value = ''
    createDialog.value?.showModal()
  }

  function closeCreateDialog() {
    if (!saving.value) createDialog.value?.close()
  }

  function openDeleteDialog(user: AdminUser) {
    if (user.id === auth.user?.id) return
    selectedUser.value = user
    deleteError.value = ''
    deleteDialog.value?.showModal()
  }

  function closeDeleteDialog() {
    if (deleting.value) return
    deleteDialog.value?.close()
    selectedUser.value = null
    deleteError.value = ''
  }

  async function remove() {
    if (!selectedUser.value || deleting.value) return
    deleting.value = true
    deleteError.value = ''
    try {
      const userId = selectedUser.value.id
      await deleteUser(userId)
      users.value = users.value.filter((user) => user.id !== userId)
      deleteDialog.value?.close()
      selectedUser.value = null
    } catch (error) {
      deleteError.value = errorMessage(error)
    } finally {
      deleting.value = false
    }
  }

  async function submit() {
    if (
      !form.value.username ||
      !form.value.email ||
      !form.value.first_name ||
      !form.value.last_name ||
      !form.value.password ||
      saving.value
    )
      return
    saving.value = true
    saveError.value = ''
    try {
      const user = await createUser(form.value)
      createDialog.value?.close()
      await router.push({ name: 'admin-user-detail', params: { userId: user.id } })
    } catch (error) {
      saveError.value = errorMessage(error)
    } finally {
      saving.value = false
    }
  }

  onMounted(load)

  return {
    users,
    groups,
    loading,
    saving,
    loadError,
    saveError,
    selectedUser,
    deleting,
    deleteError,
    currentUserId: computed(() => auth.user?.id ?? null),
    search,
    form,
    filteredUsers,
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
