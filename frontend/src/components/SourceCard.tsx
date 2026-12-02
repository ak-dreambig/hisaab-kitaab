import { FileText } from 'lucide-react'
import type { SourceOut } from '@/lib/api'
import { sourceLabel, stripDashes } from '@/lib/citations'

export function SourceCard({
  source,
  onSelect,
  selected,
}: {
  source: SourceOut
  onSelect?: (source: SourceOut) => void
  selected?: boolean
}) {
  return (
    <button
      type="button"
      onClick={() => onSelect?.(source)}
      aria-label={`Source ${source.n}: ${sourceLabel(source)}, page ${source.page}`}
      aria-pressed={selected}
      className={`flex w-full gap-3 rounded-lg border bg-surface p-3 text-start transition-colors hover:border-primary/50 focus-visible:outline-2 focus-visible:outline-focus ${
        selected ? 'border-primary ring-1 ring-primary/40' : 'border-border'
      }`}
    >
      <span
        className="flex size-7 shrink-0 items-center justify-center rounded-md bg-primary text-sm font-semibold text-white"
        aria-hidden="true"
      >
        {source.n}
      </span>
      <span className="min-w-0 flex-1">
        <span className="flex items-start gap-1.5">
          <FileText className="mt-0.5 size-4 shrink-0 text-muted" aria-hidden="true" />
          <span className="text-sm font-semibold leading-snug text-ink">
            {sourceLabel(source)}
          </span>
        </span>
        <span className="mt-1 line-clamp-2 block text-sm leading-relaxed text-muted">
          {stripDashes(source.excerpt)}
        </span>
        <span className="mt-1.5 block text-xs text-faint">
          Page {source.page}
          {source.reference ? ` · ${stripDashes(source.reference)}` : ''}
        </span>
      </span>
    </button>
  )
}
