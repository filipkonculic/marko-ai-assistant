const functionalityIcons = {
  chat: 'book',
  email: 'mail',
  calendar: 'calendar',
  jira: 'jira',
  slack: 'slack',
} as const

export function functionalityIcon(code: string) {
  return functionalityIcons[code as keyof typeof functionalityIcons] ?? 'settings'
}
