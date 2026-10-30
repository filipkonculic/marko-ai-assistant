import type {
  CalendarEventProposal,
  CalendarEventProposalPayload,
  CalendarProposalFormValues,
} from './types'

const missingValue = 'Nije definisano'

export function shiftCalendarDate(value: string, days: number) {
  const date = new Date(`${value}T00:00:00Z`)
  date.setUTCDate(date.getUTCDate() + days)
  return date.toISOString().slice(0, 10)
}

export function calendarDateInput(value: string) {
  return value.slice(0, 10)
}

export function calendarDateTimeInput(value: string | null, timezone: string) {
  if (!value) return ''
  const parts = new Intl.DateTimeFormat('en-CA', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
    timeZone: timezone,
  }).formatToParts(new Date(value))
  const values = Object.fromEntries(parts.map((part) => [part.type, part.value]))
  return `${values.year}-${values.month}-${values.day}T${values.hour}:${values.minute}`
}

export function calendarProposalForm(proposal: CalendarEventProposal): CalendarProposalFormValues {
  return {
    title: proposal.title,
    description: proposal.description,
    location: proposal.location,
    isAllDay: proposal.is_all_day,
    startsAt: proposal.is_all_day
      ? proposal.starts_on
        ? calendarDateInput(proposal.starts_on)
        : ''
      : calendarDateTimeInput(proposal.starts_at, proposal.timezone),
    endsAt: proposal.is_all_day
      ? proposal.ends_on
        ? calendarDateInput(shiftCalendarDate(proposal.ends_on, -1))
        : ''
      : calendarDateTimeInput(proposal.ends_at, proposal.timezone),
  }
}

export function isCalendarProposalComplete(form: CalendarProposalFormValues) {
  const orderedDates = form.isAllDay ? form.endsAt >= form.startsAt : form.endsAt > form.startsAt
  return Boolean(form.title.trim() && form.startsAt && form.endsAt && orderedDates)
}

export function calendarProposalPayload(
  form: CalendarProposalFormValues,
): CalendarEventProposalPayload {
  return {
    title: form.title.trim(),
    description: form.description.trim(),
    location: form.location.trim(),
    is_all_day: form.isAllDay,
    starts_at: form.isAllDay || !form.startsAt ? null : `${form.startsAt}:00`,
    ends_at: form.isAllDay || !form.endsAt ? null : `${form.endsAt}:00`,
    starts_on: form.isAllDay && form.startsAt ? form.startsAt.slice(0, 10) : null,
    ends_on: form.isAllDay && form.endsAt ? shiftCalendarDate(form.endsAt.slice(0, 10), 1) : null,
  }
}

export function formatCalendarDateTime(value: string | null, timezone: string) {
  if (!value) return missingValue
  return new Intl.DateTimeFormat('bs-BA', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: timezone,
  }).format(new Date(value))
}

export function formatCalendarDate(value: string | null) {
  if (!value) return missingValue
  return new Intl.DateTimeFormat('bs-BA', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(new Date(`${value}T00:00:00Z`))
}

export function calendarProposalText(proposal: CalendarEventProposal) {
  const start = proposal.is_all_day ? proposal.starts_on : proposal.starts_at
  const end = proposal.is_all_day
    ? proposal.ends_on
      ? shiftCalendarDate(proposal.ends_on, -1)
      : null
    : proposal.ends_at
  const lines = [
    `Naziv: ${proposal.title || missingValue}`,
    `Lokacija: ${proposal.location || missingValue}`,
    `Početak: ${start || missingValue}`,
    `Završetak: ${end || missingValue}`,
  ]
  if (proposal.description) lines.push(`Opis: ${proposal.description}`)
  return lines.join('\n')
}
