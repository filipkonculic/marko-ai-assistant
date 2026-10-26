import { refreshCsrfToken, request } from '../../../../../services/http'
import type { AdminUser, UserCreatePayload, UserPayload } from '../types'

export const listUsers = () => request<AdminUser[]>('/auth/admin/users/')

export const getUser = (userId: number) => request<AdminUser>(`/auth/admin/users/${userId}/`)

export async function createUser(payload: UserCreatePayload) {
  await refreshCsrfToken()
  return request<AdminUser>('/auth/admin/users/', { method: 'POST', body: payload })
}

export async function updateUser(userId: number, payload: UserPayload) {
  await refreshCsrfToken()
  return request<AdminUser>(`/auth/admin/users/${userId}/`, {
    method: 'PATCH',
    body: payload,
  })
}

export async function updateUserPassword(userId: number, password: string) {
  await refreshCsrfToken()
  return request<void>(`/auth/admin/users/${userId}/password/`, {
    method: 'POST',
    body: { password },
  })
}

export async function deleteUser(userId: number) {
  await refreshCsrfToken()
  return request<void>(`/auth/admin/users/${userId}/`, { method: 'DELETE' })
}
