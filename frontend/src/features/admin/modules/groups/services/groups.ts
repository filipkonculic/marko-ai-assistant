import { refreshCsrfToken, request } from '../../../../../services/http'
import type { Group, GroupPayload } from '../types'

export const listGroups = () => request<Group[]>('/auth/admin/groups/')

export const getGroup = (groupId: number) => request<Group>(`/auth/admin/groups/${groupId}/`)

export async function createGroup(payload: GroupPayload) {
  await refreshCsrfToken()
  return request<Group>('/auth/admin/groups/', { method: 'POST', body: payload })
}

export async function updateGroup(groupId: number, payload: GroupPayload) {
  await refreshCsrfToken()
  return request<Group>(`/auth/admin/groups/${groupId}/`, {
    method: 'PATCH',
    body: payload,
  })
}

export async function deleteGroup(groupId: number) {
  await refreshCsrfToken()
  return request<void>(`/auth/admin/groups/${groupId}/`, { method: 'DELETE' })
}
