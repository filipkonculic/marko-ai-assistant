import { refreshCsrfToken, request } from '../../../services/http'
import type { CalendarEventProposal, CalendarEventProposalPayload } from '../types'

const proposalPath = (proposalId: number) => `/scheduling/proposals/${proposalId}/`

export async function updateCalendarProposal(
  proposalId: number,
  payload: CalendarEventProposalPayload,
) {
  await refreshCsrfToken()
  return request<CalendarEventProposal>(proposalPath(proposalId), {
    method: 'PATCH',
    body: payload,
  })
}

export async function confirmCalendarProposal(proposalId: number) {
  await refreshCsrfToken()
  return request<CalendarEventProposal>(`${proposalPath(proposalId)}confirm/`, {
    method: 'POST',
  })
}

export async function cancelCalendarProposal(proposalId: number) {
  await refreshCsrfToken()
  return request<CalendarEventProposal>(`${proposalPath(proposalId)}cancel/`, {
    method: 'POST',
  })
}
