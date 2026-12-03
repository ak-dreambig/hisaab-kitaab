import { Children, useMemo } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import type { SourceOut } from '@/lib/api'
import { parseAnswerCitations } from '@/lib/citations'

/** Inline citation pill: a real button, keyboard-focusable, >=24px target. */
export function CitationPill({
  n,
  source,
  onSelect,
}: {
  n: number
  source: SourceOut
  onSelect?: (source: SourceOut) => void
}) {
  return (
    <button
      type="button"
      onClick={() => onSelect?.(source)}
      aria-label={`Source ${n}: ${source.document}, ${source.section}`}
      title={`${source.document}, ${source.section}, page ${source.page}`}
      className="mx-0.5 inline-flex min-h-5 min-w-5 items-center justify-center rounded-full border border-primary/40 bg-primary/5 px-1.5 align-baseline text-xs font-semibold text-primary transition-colors hover:bg-primary hover:text-white focus-visible:outline-2 focus-visible:outline-focus"
    >
      {n}
    </button>
  )
}

const markdownComponents = {
  a: ({ ...props }: React.AnchorHTMLAttributes<HTMLAnchorElement>) => (
    <a {...props} target="_blank" rel="noopener noreferrer" className="text-link underline underline-offset-2 hover:text-primary" />
  ),
  blockquote: ({ ...props }: React.BlockquoteHTMLAttributes<HTMLQuoteElement>) => (
    <blockquote
      {...props}
      className="my-3 border-s-4 border-primary bg-quote-bg py-2 pe-3 ps-4 font-serif text-[16.5px] leading-relaxed text-ink"
    />
  ),
  table: ({ ...props }: React.TableHTMLAttributes<HTMLTableElement>) => (
    <div className="my-3 overflow-x-auto rounded-lg border border-border">
      <table {...props} className="w-full border-collapse text-[15px]" />
    </div>
  ),
  th: ({ ...props }: React.ThHTMLAttributes<HTMLTableCellElement>) => (
    <th {...props} className="border-b border-border bg-surface px-3 py-2 text-start font-semibold" />
  ),
  td: ({ ...props }: React.TdHTMLAttributes<HTMLTableCellElement>) => (
    <td {...props} className="tabular border-b border-border/60 px-3 py-2 align-top" />
  ),
  code: ({ ...props }: React.HTMLAttributes<HTMLElement>) => (
    <code {...props} className="rounded bg-user px-1.5 py-0.5 text-[0.9em] font-medium" />
  ),
  h2: ({ ...props }: React.HTMLAttributes<HTMLHeadingElement>) => (
    <h2 {...props} className="mb-2 mt-5 font-serif text-[22px] font-semibold leading-snug text-ink" />
  ),
  h3: ({ ...props }: React.HTMLAttributes<HTMLHeadingElement>) => (
    <h3 {...props} className="mb-1.5 mt-4 font-serif text-lg font-semibold leading-snug text-ink" />
  ),
  p: ({ children, ...props }: React.HTMLAttributes<HTMLParagraphElement>) => {
    const text = Children.toArray(children)
      .map((c) => (typeof c === 'string' ? c : ''))
      .join('')
    if (text.trimStart().startsWith('In short')) {
      return (
        <p
          {...props}
          className="my-3 rounded-xl border border-primary/25 bg-primary/5 px-4 py-3 leading-relaxed"
        >
          {children}
        </p>
      )
    }
    return <p {...props} className="my-3 first:mt-0 last:mb-0">{children}</p>
  },
  ul: ({ ...props }: React.HTMLAttributes<HTMLUListElement>) => (
    <ul {...props} className="my-3 list-disc space-y-2 pl-6" />
  ),
  ol: ({ ...props }: React.HTMLAttributes<HTMLOListElement>) => (
    <ol {...props} className="my-3 list-decimal space-y-2 pl-6" />
  ),
  li: ({ ...props }: React.HTMLAttributes<HTMLLIElement>) => (
    <li {...props} className="leading-relaxed ps-1" />
  ),
}

/** Render an answer as markdown, with [N] markers replaced by pill
 * buttons (only when they map to a retrieved source). Tolerates
 * incomplete markdown while streaming. */
export function AnswerBody({
  answer,
  sources,
  usedNumbers,
  streaming,
  onSelectSource,
}: {
  answer: string
  sources: SourceOut[]
  usedNumbers?: number[] | null
  streaming?: boolean
  onSelectSource?: (source: SourceOut) => void
}) {
  const segments = useMemo(
    () => parseAnswerCitations(answer, sources, usedNumbers),
    [answer, sources, usedNumbers],
  )

  return (
    <div className={`answer-body text-ink ${streaming ? 'stream-cursor' : ''}`}>
      {segments.map((seg, i) =>
        seg.type === 'cite' ? (
          <CitationPill
            key={`cite-${i}`}
            n={seg.n}
            source={seg.source}
            onSelect={onSelectSource}
          />
        ) : (
          <ReactMarkdown
            key={`text-${i}`}
            remarkPlugins={[remarkGfm]}
            components={markdownComponents}
          >
            {seg.text}
          </ReactMarkdown>
        ),
      )}
    </div>
  )
}
