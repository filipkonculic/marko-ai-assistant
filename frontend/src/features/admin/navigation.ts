export interface AdminNavigationItem {
  label: string
  routeName: string
  icon: 'open-book' | 'user' | 'users'
}

export interface AdminNavigationGroup {
  label: string
  items: AdminNavigationItem[]
}

export const adminNavigation: AdminNavigationGroup[] = [
  {
    label: 'Administracija',
    items: [
      { label: 'Korisnici', routeName: 'admin-users', icon: 'user' },
      { label: 'Grupe', routeName: 'admin-groups', icon: 'users' },
      { label: 'Baza znanja', routeName: 'admin-documents', icon: 'open-book' },
    ],
  },
]

export const adminHomeRouteName = adminNavigation.flatMap((group) => group.items).at(0)?.routeName

if (!adminHomeRouteName) {
  throw new Error('Administratorska navigacija mora imati najmanje jednu stavku.')
}
