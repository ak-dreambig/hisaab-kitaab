import { useRef } from 'react'
import { ArrowUp, Square } from 'lucide-react'
import { Button } from '@/components/ui/button'

export function Composer({
  value,
  onChange,
  onSend,
  onStop,
  streaming,
  disabled,
  placeholder,
  hint,
  sendLabel,
  stopLabel,
  inputRef,
}: {
  value: string
  onChange: (value: string) => void
  onSend: () => void
  onStop: () => void
  streaming: boolean
  disabled?: boolean
  placeholder?: string
  hint?: string
  sendLabel?: string
  stopLabel?: string
  /** External ref so the "Start a Chat" tile can focus the composer. */
  inputRef?: React.RefObject<HTMLTextAreaElement | null>
}) {
  const localRef = useRef<HTMLTextAreaElement>(null)
  const ref = inputRef ?? localRef

  const autoGrow = () => {
    const el = ref.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 200)}px`
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      if (!streaming && value.trim()) onSend()
    }
  }

  return (
    <div className="border-t border-border bg-bg/95 px-3 pb-3 pt-2 backdrop-blur sm:px-6">
      <div className="mx-auto max-w-3xl">
        <label htmlFor="composer" className="sr-only">
          Ask a question about KPRA sales tax on services
        </label>
        <div className="flex items-end gap-2 rounded-xl border border-border bg-surface px-3 py-2 shadow-[0_1px_2px_rgba(15,23,42,0.06)] focus-within:border-primary/60 focus-within:ring-1 focus-within:ring-primary/40">
          <textarea
            ref={ref}
            id="composer"
            name="question"
            rows={1}
            value={value}
            onChange={(e) => {
              onChange(e.target.value)
              autoGrow()
            }}
            onKeyDown={handleKeyDown}
            placeholder={placeholder ?? 'Ask about KPRA tax: rates, deadlines, exemptions…'}
            autoComplete="off"
            spellCheck={false}
            disabled={disabled}
            className="max-h-[200px] min-h-[24px] w-full resize-none bg-transparent text-[16px] leading-relaxed text-ink placeholder:text-faint disabled:opacity-60"
          />
          {streaming ? (
            <Button
              type="button"
              size="icon"
              variant="secondary"
              onClick={onStop}
              aria-label={stopLabel ?? 'Stop generating'}
              title={stopLabel ?? 'Stop generating'}
              className="shrink-0 rounded-full"
            >
              <Square className="size-4" aria-hidden="true" />
            </Button>
          ) : (
            <Button
              type="button"
              size="icon"
              onClick={onSend}
              disabled={!value.trim() || disabled}
              aria-label={sendLabel ?? 'Send question'}
              title={sendLabel ?? 'Send (Enter)'}
              className="shrink-0 rounded-full bg-primary text-white hover:bg-primary-deep"
            >
              <ArrowUp className="size-4" aria-hidden="true" />
            </Button>
          )}
        </div>
        <p className="mt-1.5 text-center text-xs text-faint">
          {hint ??
            'Answers cite KPRA law. Figures are calculated from the rate table, not generated. Enter sends, Shift+Enter adds a line.'}
        </p>
      </div>
    </div>
  )
}
