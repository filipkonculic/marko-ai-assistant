import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorMessage } from '../../../../../services/http'
import { useAuthStore } from '../../../../auth/stores/auth'
import { listGroups } from '../../groups/services/groups'
import type { Group } from '../../groups/types'
import { listFunctionalities } from '../../runtime-config/services/runtimeConfig'
import { getUser, updateUser, updateUserPassword } from '../services/users'
import type { AdminUser, UserPayload } from '../types'

function emptyUserForm(): UserPayload {
  return {
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    is_staff: false,
    group_ids: [],
  }
}

function userForm(user: AdminUser): UserPayload {
  return {
    username: user.username,
    email: user.email,
    first_name: user.first_name,
    last_name: user.last_name,
    is_staff: user.is_staff,
    group_ids: user.is_staff ? [] : user.groups.map((group) => group.id),
  }
}

export function useUserDetail() {
  const auth = useAuthStore()
  const route = useRoute()
  const router = useRouter()
  const userId = computed(() => Number(route.params.userId))
  const user = ref<AdminUser | null>(null)
  const groups = ref<Group[]>([])
  const form = ref<UserPayload>(emptyUserForm())
  const password = ref('')
  const passwordConfirmation = ref('')
  const loading = ref(true)
  const saving = ref(false)
  const changingPassword = ref(false)
  const loadError = ref('')
  const formError = ref('')
  const formSuccess = ref('')
  const passwordError = ref('')
  const passwordSuccess = ref('')
  const isOwnAccount = computed(() => auth.user?.id === userId.value)
  const calendarEnabled = ref(false)

  async function load() {
    if (!Number.isInteger(userId.value) || userId.value < 1) {
      await router.replace({ name: 'admin-users' })
      return
    }
    loading.value = true
    loadError.value = ''
    try {
      const [userValue, groupValues, functionalities] = await Promise.all([
        getUser(userId.value),
        listGroups(),
        listFunctionalities(),
      ])
      user.value = userValue
      groups.value = groupValues
      calendarEnabled.value = functionalities.some(
        (functionality) => functionality.code === 'calendar' && functionality.is_active,
      )
      form.value = userForm(userValue)
    } catch (error) {
      loadError.value = errorMessage(error)
    } finally {
      loading.value = false
    }
  }

  async function save() {
    if (
      !user.value?.is_active ||
      !form.value.username ||
      !form.value.email ||
      !form.value.first_name ||
      !form.value.last_name ||
      saving.value
    )
      return
    saving.value = true
    formError.value = ''
    formSuccess.value = ''
    try {
      user.value = await updateUser(userId.value, form.value)
      form.value = userForm(user.value)
      if (isOwnAccount.value) await auth.refreshSession()
      formSuccess.value = 'Izmjene su sačuvane.'
    } catch (error) {
      formError.value = errorMessage(error)
    } finally {
      saving.value = false
    }
  }

  async function changePassword() {
    if (!user.value?.is_active) return
    passwordError.value = ''
    passwordSuccess.value = ''
    if (password.value !== passwordConfirmation.value) {
      passwordError.value = 'Lozinke se ne podudaraju.'
      return
    }
    if (!password.value || changingPassword.value) return
    changingPassword.value = true
    try {
      await updateUserPassword(userId.value, password.value)
      password.value = ''
      passwordConfirmation.value = ''
      passwordSuccess.value = 'Lozinka je promijenjena.'
    } catch (error) {
      passwordError.value = errorMessage(error)
    } finally {
      changingPassword.value = false
    }
  }

  onMounted(load)
  return {
    user,
    groups,
    form,
    password,
    passwordConfirmation,
    loading,
    saving,
    changingPassword,
    loadError,
    formError,
    formSuccess,
    passwordError,
    passwordSuccess,
    isOwnAccount,
    calendarEnabled,
    load,
    save,
    changePassword,
  }
}
