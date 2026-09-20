export interface User {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  is_staff: boolean
  groups: string[]
}

export interface Credentials {
  username: string
  password: string
}

export interface LoginResponse {
  user: User
  csrfToken: string
}

export type SessionStatus = 'unknown' | 'authenticated' | 'anonymous' | 'unavailable'
