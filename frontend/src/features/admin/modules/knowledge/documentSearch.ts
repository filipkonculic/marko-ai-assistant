import type { KnowledgeDocument } from './types'

const searchLocale = 'sr-Latn'

export function matchesDocumentSearch(document: KnowledgeDocument, search: string): boolean {
  const query = search.trim().toLocaleLowerCase(searchLocale)
  if (!query) return true

  return [
    document.title,
    document.description,
    ...document.allowed_groups.map((group) => group.name),
  ]
    .join(' ')
    .toLocaleLowerCase(searchLocale)
    .includes(query)
}
