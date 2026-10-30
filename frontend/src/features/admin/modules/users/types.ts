import type { Group } from '../groups/types'

export interface AdminUser {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  is_active: boolean
  is_staff: boolean
  groups: Group[]
  last_login: string | null
  date_joined: string
}

export interface UserPayload {
  username: string
  email: string
  first_name: string
  last_name: string
  is_staff: boolean
  group_ids: number[]
}

export interface UserCreatePayload extends UserPayload {
  password: string
}

export interface NextcloudCalendarAccount {
  username: string
  has_app_password: boolean
  calendar_url: string
  calendar_display_name: string
}

export interface NextcloudCalendarAccountPayload {
  username: string
  app_password?: string
  calendar_url: string
  calendar_display_name: string
}

export interface CalendarCandidate {
  url: string
  display_name: string
}

export interface CalendarAccountCheckResult {
  calendars: CalendarCandidate[]
}

export interface CalendarAccountCheckPayload {
  username: string
  app_password?: string
}
