import {
  Calculator,
  CalendarDays,
  MessageSquarePlus,
} from 'lucide-react'
import type { Lang, Strings } from '@/lib/i18n'
import type { View } from '@/lib/views'

const TILES: {
  id: 'chat' | View
  icon: typeof Calculator
  chip: string
  en: { title: string }
  ur: { title: string }
}[] = [
  {
    id: 'chat',
    icon: MessageSquarePlus,
    chip: 'bg-[#1E3A8A]',
    en: {
      title: 'Start a Chat',
    },
    ur: {
      title: 'چیٹ شروع کریں',
    },
  },
  {
    id: 'calculators',
    icon: Calculator,
    chip: 'bg-[#065F46]',
    en: {
      title: 'Calculators',
    },
    ur: {
      title: 'کیلکولیٹر',
    },
  },
  {
    id: 'calendar',
    icon: CalendarDays,
    chip: 'bg-[#92400E]',
    en: {
      title: 'Tax Calendar',
    },
    ur: {
      title: 'ٹیکس کیلنڈر',
    },
  },
]

export function EmptyState({
  lang,
  t,
  onNavigate,
  onStartChat,
}: {
  lang: Lang
  t: Strings
  onNavigate: (view: View) => void
  onStartChat: () => void
}) {
  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col items-center px-4 pb-8 pt-2 text-center sm:pt-4">
      {/* Hero: the user's Bab-e-Khyber artwork, background removed to
          transparent so it blends into the page like a real component,
          and the bottom cropped tight just below the diamond dot under
          the blue حساب کتاب calligraphy. No font overlay: the name is
          baked into the picture. */}
      <div className="w-full max-w-[624px]">
        <img
          src="/bab-e-khyber-gate.png"
          alt="Bab-e-Khyber gate with Hisaab Kitaab written in calligraphy"
          width={1536}
          height={838}
          className="w-full"
        />
      </div>
      <p className="mt-2.5 text-base font-semibold uppercase tracking-[0.2em] text-accent">
        {lang === 'ur' ? 'حساب کتاب' : 'Hisaab Kitaab'}
      </p>
      <p className="text-xs text-faint">{t.brandTagline}</p>
      <p className="mt-4 max-w-[60ch] text-[15px] leading-relaxed text-muted">
        {t.emptySub}
      </p>
      {lang === 'ur' && t.answersEnglishNote && (
        <p className="mt-1.5 max-w-[60ch] text-sm leading-relaxed text-faint">
          {t.answersEnglishNote}
        </p>
      )}

      {/* Feature tiles */}
      <div className="mt-4 grid w-full grid-cols-2 gap-3 sm:grid-cols-3">
        {TILES.map(({ id, icon: Icon, chip, en, ur }) => {
          const copy = lang === 'ur' ? ur : en
          return (
            <button
              key={id}
              type="button"
              onClick={() => (id === 'chat' ? onStartChat() : onNavigate(id))}
              className="group flex flex-col items-center gap-2.5 rounded-xl border border-border bg-surface px-2 py-4 text-center shadow-[0_1px_2px_rgba(15,23,42,0.05)] transition-colors hover:border-primary/60 hover:bg-primary/5 focus-visible:outline-2 focus-visible:outline-focus"
            >
              <span
                className={`flex size-12 shrink-0 items-center justify-center rounded-xl text-white ${chip}`}
              >
                <Icon className="size-6" aria-hidden="true" />
              </span>
              <span className="block text-sm font-semibold leading-snug text-ink">
                {copy.title}
              </span>
            </button>
          )
        })}
      </div>
    </div>
  )
}
