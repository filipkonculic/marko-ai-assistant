import type { Group } from '../knowledge/types'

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
  is_active: boolean
  is_staff: boolean
  group_ids: number[]
}

export interface UserCreatePayload extends UserPayload {
  password: string
}
