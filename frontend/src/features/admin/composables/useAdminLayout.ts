import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { errorMessage } from '../../../services/http'
import { useAuthStore } from '../../auth/stores/auth'
import { getUserDisplayName } from '../../auth/user'

export function useAdminLayout() {
  const auth = useAuthStore()
  const router = useRouter()
  const userDisplayName = computed(() => getUserDisplayName(auth.user))
  const username = computed(() => auth.user?.username ?? '')
  const logoutError = ref('')

  async function logout() {
    if (auth.busy) return
    logoutError.value = ''
    try {
      await auth.logout()
      await router.replace({ name: 'login' })
    } catch (error) {
      logoutError.value = errorMessage(error)
    }
  }

  return { auth, userDisplayName, username, logoutError, logout }
}
