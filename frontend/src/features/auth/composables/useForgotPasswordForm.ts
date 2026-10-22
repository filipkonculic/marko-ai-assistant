import { ref, useTemplateRef } from 'vue'
import AppInput from '../../../components/ui/AppInput.vue'
import { errorMessage } from '../../../services/http'
import { requestPasswordReset } from '../services/auth'

export function useForgotPasswordForm() {
  const email = ref('')
  const emailError = ref('')
  const formError = ref('')
  const busy = ref(false)
  const submitted = ref(false)
  const emailInput = useTemplateRef<InstanceType<typeof AppInput>>('emailInput')

  async function submit() {
    const value = email.value.trim()
    emailError.value = value ? '' : 'Unesite email adresu.'
    formError.value = ''
    if (emailError.value || busy.value) {
      emailInput.value?.focus()
      return
    }

    busy.value = true
    try {
      await requestPasswordReset(value)
      submitted.value = true
    } catch (error) {
      formError.value = errorMessage(error)
    } finally {
      busy.value = false
    }
  }

  return { email, emailError, formError, busy, submitted, submit }
}
