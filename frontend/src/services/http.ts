type ErrorBody = Record<string, unknown>

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly body: ErrorBody,
  ) {
    super(typeof body.detail === 'string' ? body.detail : 'API request failed')
    this.name = 'ApiError'
  }

  get isCsrfFailure() {
    return this.status === 403 && this.message.toLowerCase().includes('csrf')
  }
}

function firstError(value: unknown): string | null {
  if (typeof value === 'string') return value
  if (Array.isArray(value)) {
    for (const item of value) {
      const message = firstError(item)
      if (message) return message
    }
  }
  if (typeof value === 'object' && value !== null) {
    for (const item of Object.values(value)) {
      const message = firstError(item)
      if (message) return message
    }
  }
  return null
}

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.isCsrfFailure) return 'Bezbjednosna provjera nije uspjela. Pokušajte ponovo.'
    if (error.status === 429) return 'Previše pokušaja. Sačekajte pa pokušajte ponovo.'
    const apiMessage = firstError(error.body)
    if (error.status >= 500 || error.status === 0) {
      if (error.status !== 0 && apiMessage) return apiMessage
      return 'Server trenutno nije dostupan. Provjerite vezu i pokušajte ponovo.'
    }
    if (apiMessage) return apiMessage
    return 'Zahtjev nije uspio. Pokušajte ponovo.'
  }
  return 'Došlo je do greške. Pokušajte ponovo.'
}

let csrfToken: string | null = null

export function setCsrfToken(token: string | null) {
  csrfToken = token
}

export async function refreshCsrfToken() {
  const result = await request<{ csrfToken: string }>('/auth/csrf/')
  setCsrfToken(result.csrfToken)
}

interface RequestOptions {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE'
  body?: unknown
  timeoutMs?: number
}

export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const method = options.method ?? 'GET'
  const headers: Record<string, string> = { Accept: 'application/json' }
  const body = options.body
  const multipart = body instanceof FormData
  if (options.body !== undefined && !multipart) headers['Content-Type'] = 'application/json'
  if (method !== 'GET' && csrfToken) headers['X-CSRFToken'] = csrfToken

  let response: Response
  try {
    response = await fetch('/api' + path, {
      method,
      headers,
      credentials: 'same-origin',
      cache: 'no-store',
      body: body === undefined ? undefined : multipart ? body : JSON.stringify(body),
      signal: AbortSignal.timeout(options.timeoutMs ?? 15000),
    })
  } catch {
    throw new ApiError(0, {})
  }

  if (response.status === 204) return undefined as T
  let data: unknown
  try {
    data = await response.json()
  } catch {
    throw new ApiError(response.ok ? 502 : response.status, {})
  }
  if (!response.ok) {
    throw new ApiError(
      response.status,
      typeof data === 'object' && data !== null ? (data as ErrorBody) : {},
    )
  }
  return data as T
}
