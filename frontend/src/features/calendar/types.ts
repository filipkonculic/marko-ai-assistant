export type CalendarProposalStatus = 'draft' | 'submitting' | 'created' | 'failed' | 'cancelled'

export interface CalendarEventProposal {
  id: number
  title: string
  description: string
  location: string
  is_all_day: boolean
  starts_at: string | null
  ends_at: string | null
  starts_on: string | null
  ends_on: string | null
  timezone: string
  status: CalendarProposalStatus
  approved_at: string | null
}

export type CalendarEventProposalPayload = Pick<
  CalendarEventProposal,
  | 'title'
  | 'description'
  | 'location'
  | 'is_all_day'
  | 'starts_at'
  | 'ends_at'
  | 'starts_on'
  | 'ends_on'
>

export interface CalendarProposalFormValues {
  title: string
  description: string
  location: string
  isAllDay: boolean
  startsAt: string
  endsAt: string
}
