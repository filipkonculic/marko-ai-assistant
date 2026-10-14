import { nextTick, ref, useTemplateRef } from 'vue'
import { useRouter } from 'vue-router'
import AppInput from '../../../components/ui/AppInput.vue'
import { ApiError, errorMessage } from '../../../services/http'
import { useAuthStore } from '../stores/auth'

export function useLoginForm() {
  const auth = useAuthStore()
  const router = useRouter()
  const username = ref('')
  const password = ref('')
  const showPassword = ref(false)
  const usernameError = ref('')
  const passwordError = ref('')
  const formError = ref('')
  const usernameInput = useTemplateRef<InstanceType<typeof AppInput>>('usernameInput')
  const passwordInput = useTemplateRef<InstanceType<typeof AppInput>>('passwordInput')
  const errorBox = useTemplateRef<HTMLDivElement>('errorBox')

  function clearError(field: 'username' | 'password') {
    if (field === 'username') usernameError.value = ''
    else passwordError.value = ''
    formError.value = ''
  }

  async function submit() {
    if (auth.busy) return
    formError.value = ''
    usernameError.value = username.value.trim() ? '' : 'Unesite korisničko ime.'
    passwordError.value = password.value ? '' : 'Unesite lozinku.'
    if (usernameError.value || passwordError.value) {
      await nextTick()
      if (usernameError.value) usernameInput.value?.focus()
      else passwordInput.value?.focus()
      return
    }
    try {
      await auth.login({ username: username.value.trim(), password: password.value })
      password.value = ''
      showPassword.value = false
      await router.replace({ name: 'chat' })
    } catch (error) {
      formError.value =
        error instanceof ApiError && error.status === 400
          ? 'Korisničko ime ili lozinka nisu ispravni.'
          : errorMessage(error)
      await nextTick()
      errorBox.value?.focus()
    }
  }

  return {
    auth,
    username,
    password,
    showPassword,
    usernameError,
    passwordError,
    formError,
    clearError,
    submit,
  }
}
