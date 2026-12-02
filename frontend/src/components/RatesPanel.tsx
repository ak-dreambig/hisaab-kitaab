import { useEffect, useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search, Table2, X } from 'lucide-react'
import { listRates } from '@/lib/api'
import { Button } from '@/components/ui/button'

function rateText(row: { rate_percent?: number | null; rate_fixed_pkr?: number | null; rate_basis?: string | null }): string {
  if (row.rate_fixed_pkr !== null && row.rate_fixed_pkr !== undefined) {
    return `Rs ${row.rate_fixed_pkr.toLocaleString('en-PK')}`
  }
  if (row.rate_percent !== null && row.rate_percent !== undefined) {
    return `${row.rate_percent}%`
  }
  return '-'
}

export function RatesPanel({
  open,
  onClose,
  onAskAbout,
}: {
  open: boolean
  onClose: () => void
  onAskAbout: (question: string) => void
}) {
  const [q, setQ] = useState('')
  const [debouncedQ, setDebouncedQ] = useState('')

  useEffect(() => {
    const t = window.setTimeout(() => setDebouncedQ(q), 300)
    return () => window.clearTimeout(t)
  }, [q])

  const { data: rows = [], isLoading } = useQuery({
    queryKey: ['rates', debouncedQ],
    queryFn: () => listRates(debouncedQ, 100),
    enabled: open,
    staleTime: 60_000,
  })

  const visible = useMemo(() => rows, [rows])

  if (!open) return null

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center bg-black/40 p-4 sm:pt-16"
      role="dialog"
      aria-modal="true"
      aria-label="KPRA rate table"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose()
      }}
    >
      <div className="flex max-h-[85vh] w-full max-w-3xl flex-col overflow-hidden rounded-xl border border-border bg-surface shadow-xl">
        <div className="flex items-center justify-between border-b border-border px-4 py-3">
          <h2 className="flex items-center gap-2 font-serif text-lg font-semibold text-ink">
            <Table2 className="size-5 text-primary" aria-hidden="true" />
            Second Schedule: rate table
          </h2>
          <Button variant="ghost" size="icon" onClick={onClose} aria-label="Close rate table">
            <X className="size-5" aria-hidden="true" />
          </Button>
        </div>
        <div className="border-b border-border px-4 py-3">
          <div className="relative">
            <Search
              className="pointer-events-none absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-faint"
              aria-hidden="true"
            />
            <label htmlFor="rates-search" className="sr-only">
              Search the rate table
            </label>
            <input
              id="rates-search"
              name="rates-search"
              type="search"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search a service, e.g. restaurant, IT, construction…"
              autoComplete="off"
              className="w-full rounded-lg border border-border bg-bg py-2 pl-8 pr-3 text-sm text-ink placeholder:text-faint focus:border-primary/60 focus:ring-1 focus:ring-primary/40"
            />
          </div>
          <p className="mt-2 text-xs text-faint">
            Rates from the Second Schedule of the KP Sales Tax on Services Act
            2022, as updated to Finance Act 2026. Every row is verified against
            the Act, figures are calculated from this table, never guessed.
          </p>
        </div>
        <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain">
          {isLoading ? (
            <p className="px-4 py-6 text-sm text-faint">Loading rates…</p>
          ) : visible.length === 0 ? (
            <p className="px-4 py-6 text-sm text-muted">
              No rate rows match “{debouncedQ}”. Try a broader word, like
              “restaurant” or “construction”.
            </p>
          ) : (
            <table className="w-full border-collapse text-sm">
              <thead className="sticky top-0 bg-surface">
                <tr className="border-b border-border text-left">
                  <th scope="col" className="px-4 py-2 font-semibold text-ink">Service</th>
                  <th scope="col" className="w-24 px-3 py-2 text-right font-semibold text-ink">Rate</th>
                  <th scope="col" className="w-28 px-3 py-2 text-right font-semibold text-ink">In force</th>
                </tr>
              </thead>
              <tbody>
                {visible.map((row) => (
                  <tr
                    key={`${row.item}-${row.service}`}
                    className="border-b border-border/60 align-top hover:bg-bg"
                  >
                    <td className="px-4 py-2.5">
                      <button
                        type="button"
                        className="text-left text-ink hover:text-link hover:underline focus-visible:outline-2 focus-visible:outline-focus"
                        onClick={() =>
                          onAskAbout(`What is the sales tax rate for ${row.service}?`)
                        }
                        title="Ask about this rate"
                      >
                        {row.service}
                      </button>
                      {row.condition && (
                        <span className="mt-0.5 block text-xs leading-relaxed text-muted">
                          {row.condition}
                        </span>
                      )}
                      <span className="mt-0.5 block text-xs text-faint">
                        Item {row.item}
                        {row.input_tax_adjustable === false
                          ? ' · no input tax adjustment'
                          : ''}
                      </span>
                    </td>
                    <td className="tabular px-3 py-2.5 text-right font-semibold text-ink">
                      {rateText(row)}
                    </td>
                    <td className="tabular px-3 py-2.5 text-right text-muted">
                      {row.effective_from ?? '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
