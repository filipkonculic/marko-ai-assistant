import type { User } from './types'

export function getUserRoleLabel(user: User | null): string {
  if (!user) return ''
  if (user.is_staff) return 'Administrator'
  return user.groups.join(', ') || 'Korisnik'
}
