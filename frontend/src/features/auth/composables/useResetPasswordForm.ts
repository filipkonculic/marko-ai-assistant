import { nextTick, ref, useTemplateRef } from 'vue'
import { useRoute } from 'vue-router'
import AppInput from '../../../components/ui/AppInput.vue'
import { errorMessage } from '../../../services/http'
import { confirmPasswordReset } from '../services/auth'

export function useResetPasswordForm() {
  const route = useRoute()
  const password = ref('')
  const passwordConfirmation = ref('')
  const passwordError = ref('')
  const confirmationError = ref('')
  const formError = ref('')
  const busy = ref(false)
  const completed = ref(false)
  const passwordInput = useTemplateRef<InstanceType<typeof AppInput>>('passwordInput')
  const confirmationInput = useTemplateRef<InstanceType<typeof AppInput>>('confirmationInput')

  async function submit() {
    passwordError.value = password.value ? '' : 'Unesite novu lozinku.'
    confirmationError.value = passwordConfirmation.value
      ? passwordConfirmation.value === password.value
        ? ''
        : 'Lozinke se ne podudaraju.'
      : 'Ponovite novu lozinku.'
    formError.value = ''
    if (passwordError.value || confirmationError.value) {
      await nextTick()
      if (passwordError.value) passwordInput.value?.focus()
      else confirmationInput.value?.focus()
      return
    }
    if (busy.value) return

    busy.value = true
    try {
      await confirmPasswordReset(
        String(route.params.uid),
        String(route.params.token),
        password.value,
        passwordConfirmation.value,
      )
      completed.value = true
    } catch (error) {
      formError.value = errorMessage(error)
    } finally {
      busy.value = false
    }
  }

  return {
    password,
    passwordConfirmation,
    passwordError,
    confirmationError,
    formError,
    busy,
    completed,
    submit,
  }
}
