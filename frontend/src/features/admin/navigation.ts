interface AdminNavigationItem {
  label: string
  routeName: string
  icon: 'open-book' | 'user' | 'users' | 'settings' | 'functionality' | 'database' | 'thumb-up'
}

export interface AdminNavigationGroup {
  label: string
  items: AdminNavigationItem[]
}

export const adminNavigation: AdminNavigationGroup[] = [
  {
    label: 'Pristup',
    items: [
      { label: 'Korisnici', routeName: 'admin-users', icon: 'user' },
      { label: 'Grupe', routeName: 'admin-groups', icon: 'users' },
    ],
  },
  {
    label: 'Znanje',
    items: [{ label: 'Dokumenti', routeName: 'admin-documents', icon: 'open-book' }],
  },
  {
    label: 'Konfiguracija asistenta',
    items: [
      { label: 'Funkcionalnosti', routeName: 'admin-functionalities', icon: 'functionality' },
      { label: 'LLM endpointi', routeName: 'admin-llm-endpoints', icon: 'database' },
    ],
  },
  {
    label: 'Povratne informacije',
    items: [{ label: 'Ocjene odgovora', routeName: 'admin-feedback', icon: 'thumb-up' }],
  },
]

export const adminHomeRouteName = adminNavigation.flatMap((group) => group.items).at(0)?.routeName

if (!adminHomeRouteName) {
  throw new Error('Administratorska navigacija mora imati najmanje jednu stavku.')
}
