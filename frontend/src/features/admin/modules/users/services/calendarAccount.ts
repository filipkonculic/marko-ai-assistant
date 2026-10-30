import { refreshCsrfToken, request } from '../../../../../services/http'
import type {
  CalendarAccountCheckResult,
  CalendarAccountCheckPayload,
  NextcloudCalendarAccount,
  NextcloudCalendarAccountPayload,
} from '../types'

const accountPath = (userId: number) => `/scheduling/admin/users/${userId}/nextcloud-account/`

export const getCalendarAccount = (userId: number) =>
  request<NextcloudCalendarAccount | null>(accountPath(userId))

export async function saveCalendarAccount(
  userId: number,
  payload: NextcloudCalendarAccountPayload,
) {
  await refreshCsrfToken()
  return request<NextcloudCalendarAccount>(accountPath(userId), { method: 'PUT', body: payload })
}

export async function checkCalendarAccount(userId: number, payload: CalendarAccountCheckPayload) {
  await refreshCsrfToken()
  return request<CalendarAccountCheckResult>(`${accountPath(userId)}check/`, {
    method: 'POST',
    body: payload,
  })
}
