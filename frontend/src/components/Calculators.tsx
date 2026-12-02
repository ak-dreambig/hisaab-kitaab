import { useState } from 'react'
import {
  AlertCircle,
  CalendarClock,
  Calculator,
  Percent,
  Receipt,
  TrendingUp,
  UtensilsCrossed,
} from 'lucide-react'
import type { CalculateBody, CalculateResult } from '@/lib/api'
import { calculate } from '@/lib/api'
import type { Lang } from '@/lib/i18n'
import { CALC_STRINGS } from '@/lib/i18n'
import { RateResultCard } from './RateResultCard'
import { Button } from '@/components/ui/button'

type Tab = 'restaurant' | 'withholding' | 'late_return' | 'late_deposit' | 'surcharge'

type WithholdingCase =
  | 'general'
  | 'advertisement'
  | 'unregistered'
  | 'government'
  | 'reduced'
  | 'exempt'

const TABS: { id: Tab; icon: typeof Calculator }[] = [
  { id: 'restaurant', icon: UtensilsCrossed },
  { id: 'withholding', icon: Percent },
  { id: 'late_return', icon: CalendarClock },
  { id: 'late_deposit', icon: Receipt },
  { id: 'surcharge', icon: TrendingUp },
]

function Field({
  label,
  children,
  hint,
}: {
  label: string
  children: React.ReactNode
  hint?: string
}) {
  return (
    <div>
      <label className="mb-1 block text-sm font-medium text-ink">{label}</label>
      {children}
      {hint && <p className="mt-1 text-xs leading-relaxed text-faint">{hint}</p>}
    </div>
  )
}

const numberInput =
  'w-full rounded-lg border border-border bg-surface px-3 py-2 text-[16px] tabular text-ink placeholder:text-faint focus:border-primary/60 focus:ring-1 focus:ring-primary/40'
const selectInput =
  'w-full rounded-lg border border-border bg-surface px-3 py-2 text-[15px] text-ink focus:border-primary/60 focus:ring-1 focus:ring-primary/40'

export function Calculators({ lang }: { lang: Lang }) {
  const t = CALC_STRINGS[lang]
  const [tab, setTab] = useState<Tab>('restaurant')
  const [result, setResult] = useState<CalculateResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  // Restaurant form
  const [amount, setAmount] = useState('100000')
  const [paymentMode, setPaymentMode] = useState<'card' | 'cash'>('card')
  const [corporate, setCorporate] = useState(false)
  // Withholding form
  const [whAmount, setWhAmount] = useState('100000')
  const [whCase, setWhCase] = useState<WithholdingCase>('general')
  const [exemptService, setExemptService] = useState('telecom')
  // Penalty forms
  const [daysLate, setDaysLate] = useState('20')
  const [taxPayable, setTaxPayable] = useState('100000')
  const [firstMiscalculation, setFirstMiscalculation] = useState(false)
  const [taxDue, setTaxDue] = useState('100000')
  const [monthsLate, setMonthsLate] = useState('3')
  const [fraud, setFraud] = useState(false)

  const switchTab = (next: Tab) => {
    setTab(next)
    setResult(null)
    setError(null)
  }

  const run = async (body: CalculateBody) => {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = await calculate(body)
      setResult(res)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Calculation failed.')
    } finally {
      setLoading(false)
    }
  }

  const submitRestaurant = () => {
    const n = Number(amount.replace(/,/g, ''))
    if (!n || n <= 0) return setError(t.errorPrefix + 'enter an amount greater than zero.')
    void run({
      kind: 'tax',
      service: 'restaurant',
      amount_pkr: n,
      payment_mode: paymentMode,
      corporate,
    })
  }

  const submitWithholding = () => {
    const n = Number(whAmount.replace(/,/g, ''))
    if (!n || n <= 0) return setError(t.errorPrefix + 'enter an amount greater than zero.')
    const body: CalculateBody = { kind: 'withholding', amount_pkr: n }
    if (whCase === 'advertisement') body.service_kind = 'advertisement'
    else if (whCase === 'unregistered') body.supplier_status = 'unregistered'
    else if (whCase === 'government') body.recipient = 'government'
    else if (whCase === 'reduced') body.service_kind = 'reduced-rate services'
    else if (whCase === 'exempt') body.service_kind = exemptService
    else body.service_kind = 'general services'
    void run(body)
  }

  const submitLateReturn = () => {
    const n = Number(daysLate)
    if (!Number.isFinite(n) || n < 0)
      return setError(t.errorPrefix + 'enter a number of days, 0 or more.')
    void run({ kind: 'late_return', days_late: n })
  }

  const submitLateDeposit = () => {
    const n = Number(taxPayable.replace(/,/g, ''))
    if (!n || n <= 0) return setError(t.errorPrefix + 'enter a tax amount greater than zero.')
    void run({ kind: 'late_deposit', tax_payable: n, first_miscalculation: firstMiscalculation })
  }

  const submitSurcharge = () => {
    const n = Number(taxDue.replace(/,/g, ''))
    const m = Number(monthsLate)
    if (!n || n <= 0) return setError(t.errorPrefix + 'enter a tax amount greater than zero.')
    if (!Number.isFinite(m) || m < 0)
      return setError(t.errorPrefix + 'enter a number of months, 0 or more.')
    void run({ kind: 'surcharge', tax_due: n, months_late: m, fraud })
  }

  const tabLabel: Record<Tab, string> = {
    restaurant: t.restaurant,
    withholding: t.withholding,
    late_return: t.lateReturn,
    late_deposit: t.lateDeposit,
    surcharge: t.surcharge,
  }

  return (
    <div className="mx-auto w-full max-w-3xl px-4 pb-10 pt-8 sm:px-6">
      <h1 className="font-serif text-3xl font-semibold text-ink">{t.title}</h1>
      <p className="mt-2 max-w-[66ch] text-[16px] leading-relaxed text-muted">{t.subtitle}</p>

      <div
        className="mt-6 grid grid-cols-2 gap-2 sm:grid-cols-5"
        role="tablist"
        aria-label={t.title}
      >
        {TABS.map(({ id, icon: Icon }) => (
          <button
            key={id}
            type="button"
            role="tab"
            aria-selected={tab === id}
            onClick={() => switchTab(id)}
            className={`flex flex-col items-center gap-1.5 rounded-xl border px-2 py-3 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-focus ${
              tab === id
                ? 'border-primary bg-primary/10 text-primary'
                : 'border-border bg-surface text-ink hover:border-primary/50'
            }`}
          >
            <Icon className="size-5" aria-hidden="true" />
            <span className="text-center leading-tight">{tabLabel[id]}</span>
          </button>
        ))}
      </div>

      <div className="mt-6 rounded-xl border border-border bg-surface p-4 sm:p-5">
        {tab === 'restaurant' && (
          <div className="space-y-4">
            <p className="text-sm text-muted">{t.restaurantServiceLabel}</p>
            <Field label={t.amount}>
              <input
                type="number"
                inputMode="decimal"
                min={0}
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                dir="ltr"
                className={numberInput}
              />
            </Field>
            <Field label={t.paymentMode}>
              <div className="flex gap-2" role="group" aria-label={t.paymentMode}>
                {(['card', 'cash'] as const).map((m) => (
                  <button
                    key={m}
                    type="button"
                    aria-pressed={paymentMode === m}
                    onClick={() => setPaymentMode(m)}
                    className={`flex-1 rounded-lg border px-3 py-2 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-focus ${
                      paymentMode === m
                        ? 'border-primary bg-primary/10 text-primary'
                        : 'border-border bg-bg text-ink hover:border-primary/50'
                    }`}
                  >
                    {m === 'card' ? t.card : t.cash}
                  </button>
                ))}
              </div>
            </Field>
            <label className="flex cursor-pointer items-center gap-2 text-sm text-ink">
              <input
                type="checkbox"
                checked={corporate}
                onChange={(e) => setCorporate(e.target.checked)}
                className="size-4 accent-[#1E3A8A]"
              />
              {t.corporate}
            </label>
            <Button onClick={submitRestaurant} disabled={loading} className="bg-primary text-white hover:bg-primary-deep">
              <Calculator className="size-4" aria-hidden="true" />
              {loading ? t.calculating : t.calculate}
            </Button>
          </div>
        )}

        {tab === 'withholding' && (
          <div className="space-y-4">
            <Field label={t.amount}>
              <input
                type="number"
                inputMode="decimal"
                min={0}
                value={whAmount}
                onChange={(e) => setWhAmount(e.target.value)}
                dir="ltr"
                className={numberInput}
              />
            </Field>
            <Field label={t.withholdingCase}>
              <select
                value={whCase}
                onChange={(e) => setWhCase(e.target.value as WithholdingCase)}
                className={selectInput}
              >
                <option value="general">{t.caseGeneral}</option>
                <option value="advertisement">{t.caseAdvertisement}</option>
                <option value="unregistered">{t.caseUnregistered}</option>
                <option value="government">{t.caseGovernment}</option>
                <option value="reduced">{t.caseReducedRate}</option>
                <option value="exempt">{t.caseExempt}</option>
              </select>
            </Field>
            {whCase === 'exempt' && (
              <Field label={t.exemptService}>
                <select
                  value={exemptService}
                  onChange={(e) => setExemptService(e.target.value)}
                  className={selectInput}
                >
                  <option value="telecom">{t.telecom}</option>
                  <option value="banking">{t.banking}</option>
                  <option value="courier">{t.courier}</option>
                </select>
              </Field>
            )}
            <Button onClick={submitWithholding} disabled={loading} className="bg-primary text-white hover:bg-primary-deep">
              <Calculator className="size-4" aria-hidden="true" />
              {loading ? t.calculating : t.calculate}
            </Button>
          </div>
        )}

        {tab === 'late_return' && (
          <div className="space-y-4">
            <Field label={t.daysLate}>
              <input
                type="number"
                inputMode="numeric"
                min={0}
                value={daysLate}
                onChange={(e) => setDaysLate(e.target.value)}
                dir="ltr"
                className={numberInput}
              />
            </Field>
            <Button onClick={submitLateReturn} disabled={loading} className="bg-primary text-white hover:bg-primary-deep">
              <Calculator className="size-4" aria-hidden="true" />
              {loading ? t.calculating : t.calculate}
            </Button>
          </div>
        )}

        {tab === 'late_deposit' && (
          <div className="space-y-4">
            <Field label={t.taxPayable}>
              <input
                type="number"
                inputMode="decimal"
                min={0}
                value={taxPayable}
                onChange={(e) => setTaxPayable(e.target.value)}
                dir="ltr"
                className={numberInput}
              />
            </Field>
            <Field label={t.firstMiscalculation} hint={t.firstMiscalculationHint}>
              <label className="flex cursor-pointer items-center gap-2 text-sm text-ink">
                <input
                  type="checkbox"
                  checked={firstMiscalculation}
                  onChange={(e) => setFirstMiscalculation(e.target.checked)}
                  className="size-4 accent-[#1E3A8A]"
                />
                {t.firstMiscalculation}
              </label>
            </Field>
            <Button onClick={submitLateDeposit} disabled={loading} className="bg-primary text-white hover:bg-primary-deep">
              <Calculator className="size-4" aria-hidden="true" />
              {loading ? t.calculating : t.calculate}
            </Button>
          </div>
        )}

        {tab === 'surcharge' && (
          <div className="space-y-4">
            <Field label={t.taxDue}>
              <input
                type="number"
                inputMode="decimal"
                min={0}
                value={taxDue}
                onChange={(e) => setTaxDue(e.target.value)}
                dir="ltr"
                className={numberInput}
              />
            </Field>
            <Field label={t.monthsLate} hint={t.monthsHint}>
              <input
                type="number"
                inputMode="decimal"
                min={0}
                value={monthsLate}
                onChange={(e) => setMonthsLate(e.target.value)}
                dir="ltr"
                className={numberInput}
              />
            </Field>
            <Field label={t.fraud} hint={t.fraudHint}>
              <label className="flex cursor-pointer items-center gap-2 text-sm text-ink">
                <input
                  type="checkbox"
                  checked={fraud}
                  onChange={(e) => setFraud(e.target.checked)}
                  className="size-4 accent-[#1E3A8A]"
                />
                {t.fraud}
              </label>
            </Field>
            <Button onClick={submitSurcharge} disabled={loading} className="bg-primary text-white hover:bg-primary-deep">
              <Calculator className="size-4" aria-hidden="true" />
              {loading ? t.calculating : t.calculate}
            </Button>
          </div>
        )}
      </div>

      {error && (
        <div className="mt-4 flex gap-2 rounded-lg border border-error/40 bg-surface p-3 text-sm text-error">
          <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
          <span>{error}</span>
        </div>
      )}

      {result && (
        <div className="mt-4">
          <RateResultCard calc={result} />
          <p className="mt-2 text-xs text-faint">{t.note}</p>
        </div>
      )}
    </div>
  )
}
