import { FileCheck } from 'lucide-react'
import type { Lang } from '@/lib/i18n'
import { CHANGES, CHANGES_STRINGS } from '@/lib/i18n'

export function WhatChanged({ lang }: { lang: Lang }) {
  const t = CHANGES_STRINGS[lang]
  return (
    <div className="mx-auto w-full max-w-3xl px-4 pb-10 pt-8 sm:px-6">
      <h1 className="font-serif text-3xl font-semibold text-ink">{t.title}</h1>
      <p className="mt-2 max-w-[66ch] text-[16px] leading-relaxed text-muted">{t.subtitle}</p>
      <p className="mt-3 inline-flex items-center gap-1.5 rounded-full border border-border bg-surface px-2.5 py-1 text-xs font-medium text-ink">
        <FileCheck className="size-3.5 text-computed" aria-hidden="true" />
        {t.effective}
      </p>

      <ol className="mt-6 space-y-3">
        {CHANGES.map((item, i) => (
          <li key={i} className="rounded-xl border border-border bg-surface p-4 sm:p-5">
            <h2 className="font-serif text-lg font-semibold leading-snug text-ink">
              {item[lang].title}
            </h2>
            <p className="mt-1.5 text-[15px] leading-relaxed text-muted">{item[lang].body}</p>
            <p className="mt-2 text-xs leading-relaxed text-faint">
              {item[lang].source}
            </p>
          </li>
        ))}
      </ol>
    </div>
  )
}
