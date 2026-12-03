/* Client-side mirror of backend services.is_vague (rag), so greetings and
 * vague one-liners get a clarifying reply instantly on the site, without a
 * backend round trip. This keeps the chat friendly even if the backend copy
 * answering is stale. Keep the word lists in sync with backend/services.py. */

const GREETINGS = new Set([
  'hello',
  'hi',
  'salam',
  'salaam',
  'aoa',
  'assalam',
  'assalamualaikum',
  'assalam-o-alaikum',
  'hey',
  'good morning',
  'good afternoon',
  'good evening',
  'adab',
  'salam alaikum',
])

const SERVICE_NOUNS = new Set([
  'restaurant',
  'hotel',
  'telecom',
  'construction',
  'health',
  'hospital',
  'beauty',
  'salon',
  'barber',
  'gym',
  'digital',
  'software',
  'advertisement',
  'advertising',
  'courier',
  'rent',
  'car',
  'ride',
  'marketplace',
  'trading',
  'laboratory',
  'lab',
  'doctor',
  'lawyer',
  'wedding',
  'marriage',
  'catering',
  'transport',
  'travel',
  'agent',
  'insurance',
  'bank',
  'banking',
  'security',
  'architect',
  'engineer',
  'consultant',
  'call',
  'franchise',
  'event',
  'cinema',
  'parking',
  'valuation',
  'saloon',
  'parlour',
  'parlor',
  'shop',
  'freelancer',
  'school',
  'clinic',
  'pharmacy',
  'petrol',
])

const TOPIC_WORDS = new Set([
  'rate',
  'rates',
  'penalty',
  'penalties',
  'return',
  'deadline',
  'deadlines',
  'registration',
  'register',
  'refund',
  'withholding',
  'withhold',
  'exempt',
  'exemption',
  'invoice',
  'surcharge',
  'appeal',
  'audit',
  'threshold',
  'payment',
  'pay',
  'file',
  'filing',
  'due',
  'adjustment',
  'input',
])

const QUESTION_WORDS = new Set([
  'how',
  'what',
  'when',
  'where',
  'why',
  'which',
  'who',
  'whose',
  'kitna',
  'kitne',
  'kitni',
  'kab',
  'kya',
  'kis',
  'kaise',
  'konsa',
])

export const CLARIFY_TEXT: Record<'greeting' | 'vague' | 'empty', string> = {
  greeting:
    'Hello! I can help with KPRA sales tax on services: rates, deadlines, penalties and registration. What would you like to know?',
  vague:
    'Happy to help. Which service is this about, and what do you want to know: the rate, a deadline, or something else?',
  empty:
    'Could you tell me a bit more? For example, which service, and what you want to know, like the tax rate on a restaurant bill.',
}

export type VagueKind = 'greeting' | 'vague' | 'empty'

/** Mirrors backend is_vague: null when the question is answerable, otherwise the kind. */
export function clientVague(question: string): VagueKind | null {
  const s = question
    .toLowerCase()
    .replace(/[^\w\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
  if (!s) return 'empty'
  if (GREETINGS.has(s)) return 'greeting'
  const toks = new Set(s.match(/[a-z]{2,}/g) ?? [])
  const greetToks = new Set<string>()
  GREETINGS.forEach((g) => {
    ;(g.match(/[a-z]{2,}/g) ?? []).forEach((w) => greetToks.add(w))
  })
  if (toks.size > 0 && [...toks].every((t) => greetToks.has(t))) return 'greeting'
  const hasAmount = /\d/.test(s) || /\b(lac|lakh|crore|thousand|rs|rupees|pkr)\b/.test(s)
  const hasService = [...toks].some((t) => SERVICE_NOUNS.has(t))
  const hasTopic = [...toks].some((t) => TOPIC_WORDS.has(t))
  if (toks.size <= 2 && !hasService && !hasAmount) return 'vague'
  if (!hasService && !hasTopic) return 'vague'
  if (
    toks.has('about') &&
    !hasService &&
    ![...toks].some((t) => QUESTION_WORDS.has(t))
  )
    return 'vague'
  return null
}
