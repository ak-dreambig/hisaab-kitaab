import { useState } from 'react'
import { Calculator, Check, Copy, RotateCcw } from 'lucide-react'
import type { CalculationOut } from '@/lib/api'
import { Button } from '@/components/ui/button'

const KIND_TITLES: Record<string, string> = {
  tax: 'Sales tax',
  late_return_penalty: 'Late-return penalty',
  late_return: 'Late-return penalty',
  late_deposit_penalty: 'Late-deposit penalty',
  late_deposit: 'Late-deposit penalty',
  surcharge: 'Default surcharge',
  default_surcharge: 'Default surcharge',
  withholding: 'Withholding tax',
}

/** Money keys are amounts in rupees; day/month keys are counts, never
 * money. A day count must read "20 days", never "Rs 20". */
const MONEY_KEYS = new Set([
  'amount_pkr',
  'tax_due',
  'tax_payable',
  'tax_pkr',
  'headline_pkr',
  'total_pkr',
])

function formatInputValue(key: string, value: unknown): string {
  if (value === null || value === undefined) return '-'
  if (typeof value === 'boolean') return value ? 'Yes' : 'No'
  if (typeof value === 'number') {
    if (key === 'days_late') return `${value} day${value === 1 ? '' : 's'}`
    if (key === 'months_late' || key === 'months') {
      return `${value} month${value === 1 ? '' : 's'}`
    }
    if (MONEY_KEYS.has(key)) return `Rs ${value.toLocaleString('en-PK')}`
    return value.toLocaleString('en-PK')
  }
  return String(value)
}

function formatInputKey(key: string): string {
  return key
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (c) => c.toUpperCase())
}

export function RateResultCard({
  calc,
  question,
  onRecalculate,
  onOpenSource,
}: {
  calc: CalculationOut
  /** Original question, so Recalculate can put it back in the composer. */
  question?: string
  onRecalculate?: (question: string) => void
  onOpenSource?: () => void
}) {
  const [copied, setCopied] = useState(false)

  const copyText = async () => {
    const text = `${KIND_TITLES[calc.kind] ?? 'Calculation'}: ${calc.headline}\n${calc.formula}\nSource: ${calc.citation}\nLaw as of ${calc.law_as_of}`
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 2000)
    } catch {
      /* clipboard unavailable, the button simply does nothing */
    }
  }

  const inputs = Object.entries(calc.inputs ?? {}).filter(
    ([, v]) => v !== null && v !== undefined && v !== '',
  )

  return (
    <article
      className="overflow-hidden rounded-xl border border-computed-border bg-computed-bg"
      aria-label={`${KIND_TITLES[calc.kind] ?? 'Calculation'} result, calculated not AI-generated`}
    >
      <div className="flex items-center gap-2 border-b border-computed-border/60 px-4 py-2.5">
        <Calculator className="size-4 text-computed" aria-hidden="true" />
        <span className="text-sm font-semibold text-computed">
          {calc.label || 'Calculated, not AI-generated'}
        </span>
        <span className="ms-auto text-xs font-medium text-muted">
          {KIND_TITLES[calc.kind] ?? 'Calculation'}
        </span>
      </div>

      <div className="px-4 py-4">
        <p className="tabular font-serif text-3xl font-semibold leading-tight text-ink">
          {calc.headline}
        </p>
        <p className="tabular mt-1.5 text-[15px] text-muted">{calc.formula}</p>

        {inputs.length > 0 && (
          <dl className="mt-3 grid grid-cols-1 gap-x-6 gap-y-1.5 border-t border-computed-border/40 pt-3 sm:grid-cols-2">
            {inputs.map(([key, value]) => (
              <div key={key} className="flex items-baseline justify-between gap-3 text-sm">
                <dt className="text-muted">{formatInputKey(key)}</dt>
                <dd className="tabular text-right font-medium text-ink">
                  {formatInputValue(key, value)}
                </dd>
              </div>
            ))}
          </dl>
        )}

        {calc.input_tax_adjustable !== null && calc.input_tax_adjustable !== undefined && (
          <p className="mt-3 text-sm text-muted">
            Input tax adjustment:{' '}
            <span className="font-medium text-ink">
              {calc.input_tax_adjustable ? 'Allowed' : 'Not allowed on this rate'}
            </span>
          </p>
        )}

        <p className="mt-3 text-xs leading-relaxed text-muted">
          {calc.citation} · Law as of{' '}
          <span className="tabular">{calc.law_as_of}</span>
        </p>

        <div className="mt-3 flex flex-wrap items-center gap-2">
          <Button variant="outline" size="sm" onClick={copyText}>
            {copied ? (
              <Check className="size-4 text-computed" aria-hidden="true" />
            ) : (
              <Copy className="size-4" aria-hidden="true" />
            )}
            {copied ? 'Copied' : 'Copy result'}
          </Button>
          {onRecalculate && question ? (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => onRecalculate(question)}
            >
              <RotateCcw className="size-4" aria-hidden="true" />
              Recalculate
            </Button>
          ) : null}
          {onOpenSource && (
            <Button variant="ghost" size="sm" onClick={onOpenSource}>
              View source
            </Button>
          )}
        </div>
      </div>

      {calc.ambiguous && (
        <div className="border-t border-computed-border/60 px-4 py-3">
          <p className="text-sm font-medium text-ink">
            Also matches closely, the schedule is ambiguous here:
          </p>
          <RateResultCard calc={calc.ambiguous} />
        </div>
      )}
    </article>
  )
}
