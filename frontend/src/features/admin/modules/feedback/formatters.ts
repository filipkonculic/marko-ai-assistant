export const feedbackDateFormatter = new Intl.DateTimeFormat('sr-Latn-BA', {
  day: '2-digit',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

export function formatDuration(durationMs: number | null): string {
  if (durationMs === null) return 'Nije dostupno'
  if (durationMs < 1000) return `${durationMs} ms`
  return `${(durationMs / 1000).toLocaleString('sr-Latn-BA', { maximumFractionDigits: 1 })} s`
}

export function fallbackLabel(reason: string): string {
  if (reason === 'no_retrieval_results') return 'Nema retrieval rezultata'
  if (reason === 'no_rerank_results') return 'Nema rezultata nakon rerankinga'
  if (reason === 'model_fallback') return 'LLM model je vratio rezervni odgovor'
  return ''
}

export function formatScore(score: number | null): string {
  return score === null
    ? 'Nije zabilježen'
    : score.toLocaleString('sr-Latn-BA', { maximumFractionDigits: 4 })
}

export function sourceSelectionLabel(status: FeedbackSourceSelectionStatus): string {
  if (status === 'used') return 'Korišten u kontekstu'
  if (status === 'below_rerank_threshold') return 'Ispod minimalnog rerank rezultata'
  if (status === 'outside_rerank_limit') return 'Izvan broja rerankiranih rezultata'
  return 'Izvan margine rerank rezultata'
}
import type { FeedbackSourceSelectionStatus } from './types'

