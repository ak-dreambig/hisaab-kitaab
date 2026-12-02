/* REST + SSE client for the KPRA RAG FastAPI backend (S7 contract).
 * Dev: Vite proxies /api -> http://127.0.0.1:8000. Production: same origin,
 * or set VITE_API_URL to the deployed backend origin (no trailing path),
 * e.g. VITE_API_URL=https://hisaab-kitaab.onrender.com
 * The stream uses fetch() + ReadableStream + AbortController, never
 * EventSource (it cannot POST or send headers). */

const API_URL = import.meta.env.VITE_API_URL as string | undefined
const BASE = API_URL ? `${API_URL.replace(/\/$/, '')}/api/v1` : '/api/v1'

export interface SourceOut {
  id: string
  n: number
  title: string
  document: string
  section: string
  page: number
  excerpt: string
  reference: string
  score: number
}

export interface CalculationOut {
  kind: string
  label: string
  headline: string
  headline_pkr?: number | null
  formula: string
  inputs: Record<string, unknown>
  citation: string
  law_as_of: string
  input_tax_adjustable?: boolean | null
  ambiguous?: CalculationOut | null
}

export interface AskResult {
  conversation_id: string
  question: string
  answer: string
  mode: string
  sources: SourceOut[]
  calculations: CalculationOut[]
  rate_card?: CalculationOut | null
  conflict?: string | null
  past_year?: number | null
  disclaimer: string
}

export interface ConversationOut {
  id: string
  title: string
  created_at: string
  updated_at: string
  message_count: number
}

export interface StoredMessage {
  role: string
  content: string
  sources: SourceOut[]
  calculations: CalculationOut[]
  rate_card?: CalculationOut | null
  mode?: string | null
  created_at: string
}

export interface ConversationDetail {
  id: string
  title: string
  created_at: string
  updated_at: string
  messages: StoredMessage[]
}

export interface RateRow {
  item: string
  service: string
  rate_percent?: number | null
  rate_fixed_pkr?: number | null
  rate_basis?: string | null
  condition?: string | null
  input_tax_adjustable?: boolean | null
  effective_from?: string | null
  source?: string | null
  source_page?: number | null
  keywords?: string[]
}

export interface Health {
  status: string
  chunks: number
  rate_rows: number
  retriever: string
  groq: string
}

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    ...init,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`Request failed (${res.status}): ${text || res.statusText}`)
  }
  return res.json() as Promise<T>
}

export function getHealth(): Promise<Health> {
  return fetchJson<Health>('/health')
}

export interface CalculateBody {
  kind: 'tax' | 'withholding' | 'late_return' | 'late_deposit' | 'surcharge'
  question?: string
  service?: string
  amount_pkr?: number
  payment_mode?: string
  corporate?: boolean
  days_late?: number
  months_late?: number
  tax_payable?: number
  tax_due?: number
  fraud?: boolean
  first_miscalculation?: boolean
  service_kind?: string
  supplier_status?: string
  recipient?: string
}

export interface CalculateResult extends CalculationOut {
  rate_pct?: number | null
  rate_basis?: string | null
  tax_pkr?: number | null
  total_pkr?: number | null
  row?: RateRow | null
}

/** Deterministic calculation, no LLM. Figures come from rate_table.py. */
export function calculate(body: CalculateBody): Promise<CalculateResult> {
  return fetchJson<CalculateResult>('/calculate', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function listRates(q = '', limit = 50): Promise<RateRow[]> {
  const params = new URLSearchParams({ limit: String(limit) })
  if (q.trim()) params.set('q', q.trim())
  const data = await fetchJson<{ count: number; rows: RateRow[] }>(
    `/rates?${params.toString()}`,
  )
  return data.rows
}

export function listConversations(): Promise<ConversationOut[]> {
  return fetchJson<ConversationOut[]>('/conversations')
}

export function getConversation(id: string): Promise<ConversationDetail> {
  return fetchJson<ConversationDetail>(`/conversations/${encodeURIComponent(id)}`)
}

export function renameConversation(id: string, title: string): Promise<ConversationDetail> {
  return fetchJson<ConversationDetail>(`/conversations/${encodeURIComponent(id)}`, {
    method: 'PATCH',
    body: JSON.stringify({ title }),
  })
}

export async function deleteConversation(id: string): Promise<void> {
  const res = await fetch(`${BASE}/conversations/${encodeURIComponent(id)}`, {
    method: 'DELETE',
  })
  if (!res.ok && res.status !== 204) {
    throw new Error(`Delete failed (${res.status})`)
  }
}

export interface StreamHandlers {
  onStatus: (stage: string, detail: string) => void
  onSources: (sources: SourceOut[]) => void
  onToken: (text: string) => void
  onDone: (result: AskResult) => void
  onError: (message: string, retryable: boolean) => void
}

/** Stream one ask turn. Resolves when the done/error event arrives.
 * Throws AbortError when the caller aborts via `signal`. */
export async function streamAsk(
  question: string,
  conversationId: string | null,
  handlers: StreamHandlers,
  signal: AbortSignal,
): Promise<void> {
  const res = await fetch(`${BASE}/ask/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, conversation_id: conversationId }),
    signal,
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`Ask failed (${res.status}): ${text || res.statusText}`)
  }
  if (!res.body) throw new Error('Streaming not supported by this browser')

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let finished = false

  const handleEvent = (raw: string) => {
    const line = raw.trim()
    if (!line.startsWith('data:')) return
    let event: Record<string, unknown>
    try {
      event = JSON.parse(line.slice(5)) as Record<string, unknown>
    } catch {
      return
    }
    switch (event.type) {
      case 'status':
        handlers.onStatus(String(event.stage ?? ''), String(event.detail ?? ''))
        break
      case 'sources':
        handlers.onSources((event.sources ?? []) as SourceOut[])
        break
      case 'token':
        handlers.onToken(String(event.text ?? ''))
        break
      case 'done':
        finished = true
        handlers.onDone({
          conversation_id: String(event.conversation_id ?? ''),
          question,
          answer: String(event.answer ?? ''),
          mode: String(event.mode ?? ''),
          sources: (event.sources ?? []) as SourceOut[],
          calculations: (event.calculations ?? []) as CalculationOut[],
          rate_card: (event.rate_card ?? null) as CalculationOut | null,
          conflict: (event.conflict ?? null) as string | null,
          past_year: (event.past_year ?? null) as number | null,
          disclaimer: String(event.disclaimer ?? ''),
        })
        break
      case 'error':
        finished = true
        handlers.onError(
          String(event.message ?? 'The answer could not be generated.'),
          Boolean(event.retryable ?? true),
        )
        break
    }
  }

  try {
    for (;;) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      let idx: number
      while ((idx = buffer.indexOf('\n\n')) !== -1) {
        const chunk = buffer.slice(0, idx)
        buffer = buffer.slice(idx + 2)
        for (const line of chunk.split('\n')) handleEvent(line)
        if (finished) return
      }
    }
    if (buffer.trim()) {
      for (const line of buffer.split('\n')) handleEvent(line)
    }
    if (!finished) {
      throw new Error('The stream ended before the answer was complete.')
    }
  } finally {
    reader.releaseLock()
  }
}
