import { ApiError, refreshCsrfToken, request, setCsrfToken } from '../../../services/http'
import type { Credentials, LoginResponse, User } from '../types'

export async function currentUser(): Promise<User | null> {
  try {
    return await request<User>('/auth/me/')
  } catch (error) {
    // Only this protected GET identifies the absence of a session.
    // A generic POST 403 can instead mean CSRF or a permission failure.
    if (
      error instanceof ApiError &&
      (error.status === 401 ||
        (error.status === 403 &&
          error.body.detail === 'Authentication credentials were not provided.'))
    )
      return null
    throw error
  }
}

export async function signIn(credentials: Credentials) {
  await refreshCsrfToken()
  const result = await request<LoginResponse>('/auth/login/', {
    method: 'POST',
    body: credentials,
  })
  setCsrfToken(result.csrfToken)
  return result.user
}

export async function signOut() {
  await refreshCsrfToken()
  try {
    await request<void>('/auth/logout/', { method: 'POST' })
  } catch (error) {
    if (!(error instanceof ApiError) || error.status !== 403) throw error
    // An expired session is already signed out. Do not mistake CSRF for expiry.
    if (await currentUser()) throw error
  }
  setCsrfToken(null)
}

export async function requestPasswordReset(email: string) {
  return request<void>('/auth/password-reset/', {
    method: 'POST',
    body: { email },
  })
}

export async function confirmPasswordReset(
  uid: string,
  token: string,
  password: string,
  passwordConfirmation: string,
) {
  return request<void>('/auth/password-reset/confirm/', {
    method: 'POST',
    body: {
      uid,
      token,
      password,
      password_confirmation: passwordConfirmation,
    },
  })
}
