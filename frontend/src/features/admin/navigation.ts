export interface AdminNavigationItem {
  label: string
  routeName: string
  icon: 'open-book' | 'user'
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
      { label: 'Baza znanja', routeName: 'admin-documents', icon: 'open-book' },
    ],
  },
]
