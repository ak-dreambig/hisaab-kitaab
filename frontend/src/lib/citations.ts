/* Citation marker validation (S3 contract).
 * The LLM may emit [N] markers; only markers that map to a retriever
 * source are rendered as pills. Unmapped markers are stripped, never
 * shown as a working-looking link. */

import type { SourceOut } from './api'

export type AnswerSegment =
  | { type: 'text'; text: string }
  | { type: 'cite'; n: number; source: SourceOut }

const MARKER = /\[(\d{1,2})\]/g

/** The site never shows em dashes or en dashes (house rule). The LLM
 * sometimes writes them into prose, so strip them at render time: a dash
 * between digits becomes a plain hyphen (a range like 15-18), any other
 * dash becomes a comma. Source cards quote the law verbatim and are
 * untouched. */
export function stripDashes(text: string): string {
  if (!text) return text
  return text
    .replace(/(\d)\s*[\u2014\u2013]\s*(\d)/g, '$1-$2')
    .replace(/\s*[\u2014\u2013]\s*/g, ', ')
    .replace(/,\s*,/g, ',')
    .replace(/^,\s+/, '')
    .replace(/,\s*$/, '')
}

/** Internal fact labels the model sometimes echoes into its prose, e.g.
 * "Rs 10,000 【DETERMINISTIC FACT (computed from s.53 ...)】". They are
 * prompt instructions, never part of an answer: strip any bracketed or
 * bare occurrence before rendering. The figure and its citation stay. */
const FACT_MARKER_RE =
  /【[^】]*?(?:DETERMINISTIC FACT|VERIFIED FIGURE)[^】]*?】|\[[^\]]*?(?:DETERMINISTIC FACT|VERIFIED FIGURE)[^\]]*?\]|(?:DETERMINISTIC FACT|VERIFIED FIGURE)\s*\([^)]*\)/gi

export function stripFactMarkers(answer: string): string {
  if (!answer) return answer
  return answer.replace(FACT_MARKER_RE, '').replace(/[ \t]{2,}/g, ' ')
}

/** Split answer text on [N] markers, keeping only mapped ones.
 * Markers are usually written before the sentence punctuation
 * ("6% [1]."), which would strand the period at the start of the
 * next segment. Move trailing . or , in front of the marker first,
 * so each segment starts a clean sentence. */
export function parseAnswerCitations(
  answer: string,
  sources: SourceOut[],
  usedNumbers?: number[] | null,
): AnswerSegment[] {
  const normalized = stripDashes(stripFactMarkers(answer)).replace(
    /\[(\d{1,2})\]([.,])/g,
    '$2[$1]',
  )
  const byN = new Map(sources.map((s) => [s.n, s]))
  const allowed =
    usedNumbers && usedNumbers.length > 0
      ? new Set(usedNumbers)
      : new Set(byN.keys())
  const segments: AnswerSegment[] = []
  let last = 0
  for (const m of normalized.matchAll(MARKER)) {
    const n = Number(m[1])
    const start = m.index ?? 0
    if (start > last) {
      segments.push({ type: 'text', text: normalized.slice(last, start) })
    }
    const source = byN.get(n)
    if (source && allowed.has(n)) {
      segments.push({ type: 'cite', n, source })
    }
    // Unmapped marker: stripped entirely (no text, no pill).
    last = start + m[0].length
  }
  if (last < normalized.length) {
    segments.push({ type: 'text', text: normalized.slice(last) })
  }
  return segments.filter((s) => s.type !== 'text' || s.text.length > 0)
}

/** Human label for a source, e.g. "KP Sales Tax on Services Act 2022, s.9". */
export function sourceLabel(source: SourceOut): string {
  const doc = source.document || source.title || 'KPRA source'
  return source.section ? `${doc}, ${source.section}` : doc
}
