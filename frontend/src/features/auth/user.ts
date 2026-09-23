import type { User } from './types'

export function getUserDisplayName(user: User | null): string {
  if (!user) return ''
  return [user.first_name, user.last_name].filter(Boolean).join(' ') || user.username
}

export function getUserRoleLabel(user: User | null): string {
  if (!user) return ''
  if (user.is_staff) return 'Administracija'
  return user.groups.join(', ') || 'Korisnik'
}
