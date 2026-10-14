import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePagination } from '../../../../../composables/usePagination'
import { errorMessage } from '../../../../../services/http'
import { listGroups } from '../../groups/services/groups'
import type { Group } from '../../groups/types'
import { createUser, listUsers } from '../services/users'
import type { AdminUser, UserCreatePayload } from '../types'

type ActivityFilter = 'all' | 'active' | 'inactive'

export const userStatusOptions = [
  { value: 'all', label: 'Svi' },
  { value: 'active', label: 'Aktivni' },
  { value: 'inactive', label: 'Neaktivni' },
] as const

function emptyUserForm(): UserCreatePayload {
  return {
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    is_active: true,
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
  const router = useRouter()
  const users = ref<AdminUser[]>([])
  const groups = ref<Group[]>([])
  const loading = ref(true)
  const saving = ref(false)
  const loadError = ref('')
  const saveError = ref('')
  const search = ref('')
  const status = ref<ActivityFilter>('all')
  const createDialog = useTemplateRef<HTMLDialogElement>('createDialog')
  const form = ref<UserCreatePayload>(emptyUserForm())

  const filteredUsers = computed(() =>
    users.value.filter((user) => {
      if (status.value === 'active' && !user.is_active) return false
      if (status.value === 'inactive' && user.is_active) return false
      return matchesUserSearch(user, search.value)
    }),
  )
  const pagination = usePagination(filteredUsers)
  watch([search, status], pagination.resetPage)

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
    search,
    status,
    statusOptions: userStatusOptions,
    form,
    filteredUsers,
    pagination,
    load,
    openCreateDialog,
    closeCreateDialog,
    submit,
  }
}
