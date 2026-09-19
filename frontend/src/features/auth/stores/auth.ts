import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import * as auth from '../services/auth'
import { errorMessage, setCsrfToken } from '../../../services/http'
import type { Credentials, SessionStatus, User } from '../types'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const status = ref<SessionStatus>('unknown')
  const connectionError = ref('')
  const busy = ref(false)
  const isAuthenticated = computed(() => status.value === 'authenticated')
  let pendingCheck: Promise<void> | null = null

  function refreshSession(): Promise<void> {
    if (pendingCheck) return pendingCheck
    pendingCheck = (async () => {
      try {
        const current = await auth.currentUser()
        user.value = current
        status.value = current ? 'authenticated' : 'anonymous'
        connectionError.value = ''
        if (!current) setCsrfToken(null)
      } catch (error) {
        user.value = null
        status.value = 'unavailable'
        connectionError.value = errorMessage(error)
      } finally {
        pendingCheck = null
      }
    })()
    return pendingCheck
  }

  async function login(credentials: Credentials) {
    if (busy.value) return
    busy.value = true
    try {
      user.value = await auth.signIn(credentials)
      status.value = 'authenticated'
      connectionError.value = ''
    } finally {
      busy.value = false
    }
  }

  async function logout() {
    if (busy.value) return
    busy.value = true
    try {
      await auth.signOut()
      user.value = null
      status.value = 'anonymous'
    } finally {
      busy.value = false
    }
  }

  return { user, status, connectionError, busy, isAuthenticated, refreshSession, login, logout }
})
