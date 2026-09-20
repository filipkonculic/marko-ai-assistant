export interface AdminNavigationItem {
  label: string
  routeName: string
  icon: 'open-book'
}

export interface AdminNavigationGroup {
  label: string
  items: AdminNavigationItem[]
}

export const adminNavigation: AdminNavigationGroup[] = [
  {
    label: 'Administracija',
    items: [{ label: 'Baza znanja', routeName: 'admin-documents', icon: 'open-book' }],
  },
]
