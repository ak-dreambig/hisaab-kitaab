import { FileText, X } from 'lucide-react'
import type { SourceOut } from '@/lib/api'
import { sourceLabel, stripDashes } from '@/lib/citations'
import { Button } from '@/components/ui/button'

/** Wide-screen source viewer (≥1280px). On narrower screens the same
 * content is shown in a dialog by App. */
export function RightPanel({
  source,
  onClose,
}: {
  source: SourceOut | null
  onClose: () => void
}) {
  return (
    <aside
      className="hidden w-[360px] shrink-0 flex-col border-l border-border bg-surface xl:flex"
      aria-label="Source viewer"
    >
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <h2 className="font-serif text-base font-semibold text-ink">Source</h2>
        <Button variant="ghost" size="icon" onClick={onClose} aria-label="Close source panel">
          <X className="size-5" aria-hidden="true" />
        </Button>
      </div>
      {source ? (
        <div className="min-h-0 flex-1 overflow-y-auto px-4 py-4">
          <p className="flex items-start gap-2 text-sm font-semibold leading-snug text-ink">
            <FileText className="mt-0.5 size-4 shrink-0 text-muted" aria-hidden="true" />
            {sourceLabel(source)}
          </p>
          <p className="mt-2 text-xs text-faint">
            Source {source.n} · Page {source.page}
          </p>
          <blockquote className="mt-3 border-s-4 border-primary bg-quote-bg px-3 py-2.5 font-serif text-[15.5px] leading-relaxed text-ink">
            {stripDashes(source.excerpt)}
          </blockquote>
          <p className="mt-3 text-xs leading-relaxed text-muted">{stripDashes(source.reference)}</p>
          <p className="mt-3 border-t border-border pt-3 text-xs leading-relaxed text-faint">
            The passage above is the exact text the answer was drawn from. The
            source, not the summary, is authoritative.
          </p>
        </div>
      ) : (
        <div className="flex-1 px-4 py-4">
          <p className="text-sm leading-relaxed text-muted">
            Select a citation number or a source card to read the exact passage
            here.
          </p>
        </div>
      )}
    </aside>
  )
}
