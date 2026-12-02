import { useMemo } from 'react'
import { CalendarDays, Clock3, FileText } from 'lucide-react'
import type { Lang } from '@/lib/i18n'
import { CALENDAR_STRINGS } from '@/lib/i18n'

function addMonths(d: Date, n: number): Date {
  return new Date(d.getFullYear(), d.getMonth() + n, 1)
}

function monthName(d: Date, locale: string): string {
  return new Intl.DateTimeFormat(locale, { month: 'long', year: 'numeric' }).format(d)
}

function fmtDate(d: Date, locale: string): string {
  return new Intl.DateTimeFormat(locale, {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(d)
}

function daysUntil(d: Date): number {
  const now = new Date()
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  return Math.round((d.getTime() - startOfToday.getTime()) / 86_400_000)
}

/** The next pay (15th) / file (18th) deadline after today, for the tax
 * period of the month before the deadline month. */
function nextDeadline(day: number): { date: Date; period: Date } {
  const now = new Date()
  let y = now.getFullYear()
  let m = now.getMonth()
  if (now.getDate() > day) {
    m += 1
    if (m > 11) {
      m = 0
      y += 1
    }
  }
  const date = new Date(y, m, day)
  const period = new Date(y, m - 1, 1)
  return { date, period }
}

export function TaxCalendar({ lang }: { lang: Lang }) {
  const t = CALENDAR_STRINGS[lang]
  const locale = lang === 'ur' ? 'ur-PK' : 'en-GB'

  const data = useMemo(() => {
    const pay = nextDeadline(15)
    const file = nextDeadline(18)
    // Cycles start with the period whose deadlines are still ahead
    // (the period of the next pay deadline), never a past period.
    const cycles = [0, 1, 2].map((i) => {
      const period = addMonths(pay.period, i)
      return {
        period,
        payDate: new Date(period.getFullYear(), period.getMonth() + 1, 15),
        fileDate: new Date(period.getFullYear(), period.getMonth() + 1, 18),
      }
    })
    return { pay, file, cycles }
  }, [])

  const deadlineCard = (
    icon: React.ReactNode,
    title: string,
    deadline: { date: Date; period: Date },
  ) => {
    const left = daysUntil(deadline.date)
    const countdown =
      left === 0 ? t.dueToday : left > 0 ? `${left} ${t.daysLeft}` : `${-left} ${t.overdueBy}`
    return (
      <div className="rounded-xl border border-border bg-surface p-4 sm:p-5">
        <div className="flex items-center gap-2">
          {icon}
          <h2 className="font-serif text-lg font-semibold text-ink">{title}</h2>
        </div>
        <p className="mt-3 font-serif text-2xl font-semibold leading-tight text-primary">
          {fmtDate(deadline.date, locale)}
        </p>
        <p className="mt-1 text-sm text-muted">
          {t.period}: {monthName(deadline.period, locale)}
        </p>
        <p className="mt-2 inline-flex items-center gap-1.5 rounded-full border border-border bg-bg px-2.5 py-1 text-xs font-medium text-ink">
          <Clock3 className="size-3.5" aria-hidden="true" />
          {countdown}
        </p>
      </div>
    )
  }

  return (
    <div className="mx-auto w-full max-w-3xl px-4 pb-10 pt-8 sm:px-6">
      <h1 className="font-serif text-3xl font-semibold text-ink">{t.title}</h1>
      <p className="mt-2 max-w-[66ch] text-[16px] leading-relaxed text-muted">{t.subtitle}</p>

      <div className="mt-6 grid gap-3 sm:grid-cols-2">
        {deadlineCard(
          <CalendarDays className="size-5 text-primary" aria-hidden="true" />,
          t.payTax,
          data.pay,
        )}
        {deadlineCard(
          <FileText className="size-5 text-primary" aria-hidden="true" />,
          t.fileReturn,
          data.file,
        )}
      </div>

      <h2 className="mt-8 font-serif text-xl font-semibold text-ink">{t.upcomingCycles}</h2>
      <div className="mt-3 overflow-hidden rounded-xl border border-border bg-surface">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-border bg-bg text-xs uppercase tracking-wide text-faint">
              <th scope="col" className="px-4 py-2.5 font-semibold">{t.period}</th>
              <th scope="col" className="px-4 py-2.5 font-semibold">{t.payBy}</th>
              <th scope="col" className="px-4 py-2.5 font-semibold">{t.fileBy}</th>
            </tr>
          </thead>
          <tbody>
            {data.cycles.map((c) => (
              <tr key={c.period.toISOString()} className="border-b border-border/60 last:border-0">
                <td className="px-4 py-3 font-medium text-ink">{monthName(c.period, locale)}</td>
                <td className="tabular px-4 py-3 text-muted">
                  {new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'short', year: 'numeric' }).format(c.payDate)}
                </td>
                <td className="tabular px-4 py-3 text-muted">
                  {new Intl.DateTimeFormat(locale, { day: 'numeric', month: 'short', year: 'numeric' }).format(c.fileDate)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-6 space-y-3">
        <p className="rounded-xl border border-gold-border/60 bg-warn-bg px-4 py-3 text-sm leading-relaxed text-warn-text">
          {t.julyNote}
        </p>
        <p className="text-sm leading-relaxed text-faint">{t.periodNote}</p>
      </div>
    </div>
  )
}
