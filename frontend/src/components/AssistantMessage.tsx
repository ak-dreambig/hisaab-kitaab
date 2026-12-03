import { useState } from 'react'
import { AlertTriangle, Check, Copy, RefreshCw, SearchX } from 'lucide-react'
import type { CalculationOut, SourceOut } from '@/lib/api'
import type { Lang, Strings } from '@/lib/i18n'
import { FOLLOW_UP_UR } from '@/lib/i18n'
import { AnswerBody } from './AnswerBody'
import { BabEKhyberLogo } from './BabEKhyberLogo'
import { RateResultCard } from './RateResultCard'
import { SourceCard } from './SourceCard'
import { Button } from '@/components/ui/button'
import { followUpsFor } from '@/lib/followups'

export interface AssistantMessageData {
  question: string
  answer: string
  sources: SourceOut[]
  calculations: CalculationOut[]
  rateCard?: CalculationOut | null
  conflict?: string | null
  mode?: string
  disclaimer?: string
  usedNumbers?: number[] | null
}

export function AssistantMessage({
  lang,
  t,
  data,
  streaming,
  statusText,
  error,
  onSelectSource,
  onRetry,
  onFollowUp,
  onRecalculate,
  onBrowseRates,
  selectedSourceId,
}: {
  lang: Lang
  t: Strings
  data: AssistantMessageData
  streaming?: boolean
  statusText?: string
  error?: string | null
  onSelectSource?: (source: SourceOut) => void
  onRetry?: () => void
  onFollowUp?: (question: string) => void
  onRecalculate?: (question: string) => void
  onBrowseRates?: () => void
  selectedSourceId?: string | null
}) {
  const [copied, setCopied] = useState(false)
  const noSources =
    data.mode === 'no-sources' || (!streaming && data.sources.length === 0 && !data.answer)

  const copyAnswer = async () => {
    try {
      await navigator.clipboard.writeText(data.answer)
      setCopied(true)
      window.setTimeout(() => setCopied(false), 2000)
    } catch {
      /* clipboard unavailable */
    }
  }

  const followUps = !streaming && !error ? followUpsFor(data.question, data.answer) : []

  return (
    <div className="py-2">
      <div className="flex items-center gap-2">
        <span className="flex size-7 items-center justify-center rounded-md bg-primary/10 text-primary">
          <BabEKhyberLogo size={22} />
        </span>
        <span className="text-sm font-semibold text-ink">
          {lang === 'ur' ? 'حساب کتاب' : 'Hisaab Kitaab'}
        </span>
        {!streaming && data.sources.length > 0 && (
          <span className="text-xs text-faint">
            {data.sources.length} source{data.sources.length === 1 ? '' : 's'}
          </span>
        )}
        {streaming && statusText && (
          <span className="text-sm text-muted" role="status">
            {statusText}
          </span>
        )}
      </div>

      <div className="mt-2.5 ps-0 sm:ps-9">
        {streaming && !data.answer && !error ? (
          <p className="flex items-center gap-2.5 py-1 text-[15px] text-muted">
            <span className="thinking-dots" aria-hidden="true">
              <span />
              <span />
              <span />
            </span>
            <span className="sr-only">Thinking</span>
          </p>
        ) : null}

        {noSources && !streaming ? (
          <div className="rounded-xl border border-border bg-surface p-4">
            <p className="flex items-center gap-2 font-semibold text-ink">
              <SearchX className="size-5 text-accent" aria-hidden="true" />
              {t.couldNotFindTitle}
            </p>
            <p className="mt-1.5 text-[15px] leading-relaxed text-muted">
              {t.couldNotFindBody.replace('{q}', data.question)}
            </p>
            <div className="mt-3">
              <Button variant="outline" size="sm" onClick={onBrowseRates}>
                {t.browseRates}
              </Button>
            </div>
          </div>
        ) : (
          <AnswerBody
            answer={data.answer}
            sources={data.sources}
            usedNumbers={data.usedNumbers}
            streaming={streaming}
            onSelectSource={onSelectSource}
          />
        )}

        {data.conflict && !streaming && (
          <div className="mt-3 flex gap-2 rounded-lg border border-warn-text/40 bg-warn-bg p-3 text-sm leading-relaxed text-warn-text">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
            <span>
              The sources disagree on this point: {data.conflict} Check the
              effective dates on the source cards below.
            </span>
          </div>
        )}

        {!streaming && data.calculations.length > 0 && (
          <div className="mt-4 space-y-3">
            {data.calculations.map((calc, i) => (
              <RateResultCard
                key={`${calc.kind}-${i}`}
                calc={calc}
                question={data.question}
                onRecalculate={onRecalculate}
                onOpenSource={
                  data.sources.length > 0
                    ? () => onSelectSource?.(data.sources[0])
                    : undefined
                }
              />
            ))}
          </div>
        )}

        {!streaming && data.sources.length > 0 && (
          <div className="mt-4">
            <h2 className="mb-2 font-serif text-base font-semibold text-ink">{t.sources}</h2>
            <div className="space-y-2">
              {data.sources.map((s) => (
                <SourceCard
                  key={s.id}
                  source={s}
                  onSelect={onSelectSource}
                  selected={selectedSourceId === s.id}
                />
              ))}
            </div>
            <p className="mt-2 text-xs leading-relaxed text-faint">
              AI-generated from the sources above. The sources, not this summary,
              are authoritative.
            </p>
          </div>
        )}

        {error && (
          <div className="mt-3 flex flex-wrap items-center gap-3 rounded-lg border border-error/40 bg-surface p-3 text-sm">
            <span className="text-error">
              {error} Your question is saved, nothing was lost.
            </span>
            {onRetry && (
              <Button variant="outline" size="sm" onClick={onRetry}>
                <RefreshCw className="size-4" aria-hidden="true" />
                {t.retry}
              </Button>
            )}
          </div>
        )}

        {!streaming && !error && data.answer && (
          <div className="mt-3 flex flex-wrap items-center gap-1.5">
            <Button variant="ghost" size="sm" onClick={copyAnswer}>
              {copied ? (
                <Check className="size-4 text-computed" aria-hidden="true" />
              ) : (
                <Copy className="size-4" aria-hidden="true" />
              )}
              {copied ? t.copied : t.copy}
            </Button>
            {onRetry && (
              <Button variant="ghost" size="sm" onClick={onRetry}>
                <RefreshCw className="size-4" aria-hidden="true" />
                {t.regenerate}
              </Button>
            )}
          </div>
        )}

        {followUps.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2" aria-label="Follow-up questions">
            {followUps.map((chip) => (
              <button
                key={chip}
                type="button"
                onClick={() => onFollowUp?.(chip)}
                className="rounded-full border border-border bg-surface px-3 py-1.5 text-sm text-ink transition-colors hover:border-primary/50 hover:bg-primary/5 focus-visible:outline-2 focus-visible:outline-focus"
              >
                {lang === 'ur' ? FOLLOW_UP_UR[chip] ?? chip : chip}
              </button>
            ))}
          </div>
        )}

        {data.disclaimer && !streaming && (
          <p className="mt-3 border-t border-border/70 pt-2.5 text-xs leading-relaxed text-faint">
            {data.disclaimer}
          </p>
        )}
      </div>
    </div>
  )
}
