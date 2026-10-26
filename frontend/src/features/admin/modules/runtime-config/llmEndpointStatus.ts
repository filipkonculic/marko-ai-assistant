import type { LlmEndpoint } from './types'

export const endpointStatus: Record<
  LlmEndpoint['last_check_status'],
  { label: string; className: string }
> = {
  available: { label: 'Dostupan endpoint', className: 'bg-emerald-600' },
  unavailable: { label: 'Nedostupan endpoint', className: 'bg-error' },
  unknown: { label: 'Endpoint nije provjeren', className: 'bg-secondary-fixed-dim' },
}
