import { useCallback, useEffect, useRef, useState } from 'react'
import { ArrowDown, FileText, Languages, Menu, Moon, Sun, WifiOff, X } from 'lucide-react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import type { CalculationOut, SourceOut } from '@/lib/api'
import { getConversation, getHealth, streamAsk } from '@/lib/api'
import { clientVague, CLARIFY_TEXT } from '@/lib/vague'
import type { Lang } from '@/lib/i18n'
import { LANG_KEY, STRINGS, readLang } from '@/lib/i18n'
import { Sidebar } from '@/components/Sidebar'
import type { AppView } from '@/components/Sidebar'
import { Composer } from '@/components/Composer'
import { EmptyState } from '@/components/EmptyState'
import { AssistantMessage } from '@/components/AssistantMessage'
import type { AssistantMessageData } from '@/components/AssistantMessage'
import { RightPanel } from '@/components/RightPanel'
import { RatesPanel } from '@/components/RatesPanel'
import { Calculators } from '@/components/Calculators'
import { TaxCalendar } from '@/components/TaxCalendar'
import { WhatChanged } from '@/components/WhatChanged'
import { Button } from '@/components/ui/button'

interface ChatMessage extends AssistantMessageData {
  id: string
  role: 'user' | 'assistant'
  content: string
  status: 'streaming' | 'done' | 'error' | 'stopped'
  statusText?: string
  error?: string | null
}

let idCounter = 0
const nextId = () => `msg-${Date.now()}-${idCounter++}`

function emptyAssistant(question: string): ChatMessage {
  return {
    id: nextId(),
    role: 'assistant',
    content: '',
    question,
    answer: '',
    sources: [],
    calculations: [],
    rateCard: null,
    conflict: null,
    mode: '',
    disclaimer: '',
    usedNumbers: null,
    status: 'streaming',
    statusText: 'Searching KPRA law…',
    error: null,
  }
}

function storedToMessages(detail: Awaited<ReturnType<typeof getConversation>>): ChatMessage[] {
  const out: ChatMessage[] = []
  let pendingUser: string | null = null
  for (const m of detail.messages) {
    if (m.role === 'user') {
      pendingUser = m.content
      out.push({
        id: nextId(),
        role: 'user',
        content: m.content,
        question: m.content,
        answer: '',
        sources: [],
        calculations: [],
        status: 'done',
      })
    } else {
      out.push({
        id: nextId(),
        role: 'assistant',
        content: m.content,
        question: pendingUser ?? '',
        answer: m.content,
        sources: m.sources ?? [],
        calculations: m.calculations ?? [],
        rateCard: m.rate_card ?? null,
        mode: m.mode ?? '',
        disclaimer: '',
        usedNumbers: null,
        status: 'done',
      })
      pendingUser = null
    }
  }
  return out
}

export default function App() {
  const queryClient = useQueryClient()
  const [dark, setDark] = useState<boolean>(() => {
    if (typeof window === 'undefined') return false
    const saved = window.localStorage.getItem('kpra-theme')
    if (saved) return saved === 'dark'
    return window.matchMedia('(prefers-color-scheme: dark)').matches
  })
  const [lang, setLang] = useState<Lang>(readLang)
  const [view, setView] = useState<AppView>('chat')
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [mobileSidebarOpen, setMobileSidebarOpen] = useState(false)
  const [activeId, setActiveId] = useState<string | null>(() => {
    const params = new URLSearchParams(window.location.search)
    return params.get('c')
  })
  const [activeTitle, setActiveTitle] = useState('New chat')
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [loadingHistory, setLoadingHistory] = useState(false)
  const [composer, setComposer] = useState('')
  const [streaming, setStreaming] = useState(false)
  const [selectedSource, setSelectedSource] = useState<SourceOut | null>(null)
  const [sourceDialogOpen, setSourceDialogOpen] = useState(false)
  const [ratesOpen, setRatesOpen] = useState(false)
  const [nearBottom, setNearBottom] = useState(true)
  const [showJump, setShowJump] = useState(false)

  const scrollRef = useRef<HTMLDivElement>(null)
  const abortRef = useRef<AbortController | null>(null)
  const tokenBufferRef = useRef('')
  const typeTimerRef = useRef<number | null>(null)
  const streamDoneRef = useRef(false)
  const doneResultRef = useRef<{
    conversation_id: string
    answer: string
    mode: string
    sources: SourceOut[]
    calculations: CalculationOut[]
    rate_card: CalculationOut | null
    conflict: string | null
    disclaimer: string
  } | null>(null)
  const shownRef = useRef(0)
  const nearBottomRef = useRef(true)
  const composerRef = useRef<HTMLTextAreaElement | null>(null)

  const t = STRINGS[lang]

  const { data: health, isError: healthError } = useQuery({
    queryKey: ['health'],
    queryFn: getHealth,
    refetchInterval: 30_000,
    retry: 1,
  })

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
    window.localStorage.setItem('kpra-theme', dark ? 'dark' : 'light')
  }, [dark])

  // Language: persist, set <html lang/dir> so the whole page flips to RTL
  // with Noto Nastaliq Urdu for interface text. Answers stay in English.
  useEffect(() => {
    document.documentElement.lang = lang === 'ur' ? 'ur' : 'en'
    document.documentElement.dir = lang === 'ur' ? 'rtl' : 'ltr'
    try {
      window.localStorage.setItem(LANG_KEY, lang)
    } catch {
      /* storage unavailable */
    }
  }, [lang])

  useEffect(() => {
    nearBottomRef.current = nearBottom
  }, [nearBottom])

  const scrollToBottom = useCallback((smooth = false) => {
    const el = scrollRef.current
    if (!el) return
    el.scrollTo({ top: el.scrollHeight, behavior: smooth ? 'smooth' : 'auto' })
  }, [])

  useEffect(() => {
    // Only auto-scroll for a live thread. On first open the empty state is
    // tall and must stay at the top (gate + name), not jump to its bottom.
    if (messages.length > 0 && nearBottomRef.current) scrollToBottom()
    setShowJump(!nearBottomRef.current && messages.length > 0)
  }, [messages, scrollToBottom])

  const handleScroll = () => {
    const el = scrollRef.current
    if (!el) return
    const near = el.scrollHeight - el.scrollTop - el.clientHeight < 100
    setNearBottom(near)
    setShowJump(!near && messages.length > 0)
  }

  const goView = useCallback((next: AppView) => {
    setView(next)
    setMobileSidebarOpen(false)
    setSelectedSource(null)
  }, [])

  const updateAssistant = useCallback((id: string, patch: Partial<ChatMessage>) => {
    setMessages((prev) => prev.map((m) => (m.id === id ? { ...m, ...patch } : m)))
  }, [])

  const ask = useCallback(
    async (question: string, replaceAssistantId?: string) => {
      const q = question.trim()
      if (!q || streaming) return
      setView('chat')
      setComposer('')
      setRatesOpen(false)
      const assistantId = replaceAssistantId ?? nextId()
      if (replaceAssistantId) {
        setMessages((prev) =>
          prev.map((m) =>
            m.id === replaceAssistantId ? { ...emptyAssistant(q), id: replaceAssistantId } : m,
          ),
        )
      } else {
        const userMsg: ChatMessage = {
          id: nextId(),
          role: 'user',
          content: q,
          question: q,
          answer: '',
          sources: [],
          calculations: [],
          status: 'done',
        }
        setMessages((prev) => [...prev, userMsg, { ...emptyAssistant(q), id: assistantId }])
      }
      // Greeting or vague one-liner: answer instantly on the site, no backend call.
      const vagueKind = clientVague(q)
      if (vagueKind) {
        const text = CLARIFY_TEXT[vagueKind]
        updateAssistant(assistantId, {
          content: text,
          answer: text,
          sources: [],
          calculations: [],
          rateCard: null,
          conflict: null,
          mode: 'clarify',
          disclaimer: '',
          usedNumbers: null,
          status: 'done',
          statusText: undefined,
        })
        return
      }
      setStreaming(true)
      setNearBottom(true)
      const controller = new AbortController()
      abortRef.current = controller
      tokenBufferRef.current = ''
      streamDoneRef.current = false
      doneResultRef.current = null
      shownRef.current = 0

      // Paced reveal: even when the backend delivers the whole answer in one
      // burst, show it a few characters at a time, very slowly, instead of
      // jumping to the end. No word extension, so the pace stays steady.
      const CHUNK = 2
      const TICK_MS = 70
      const stopPump = () => {
        if (typeTimerRef.current !== null) {
          window.clearInterval(typeTimerRef.current)
          typeTimerRef.current = null
        }
      }
      const finalizeStream = () => {
        stopPump()
        const result = doneResultRef.current
        if (!result) return
        updateAssistant(assistantId, {
          content: result.answer,
          answer: result.answer,
          sources: result.sources,
          calculations: result.calculations,
          rateCard: result.rate_card ?? null,
          conflict: result.conflict ?? null,
          mode: result.mode,
          disclaimer: result.disclaimer,
          usedNumbers: null,
          status: 'done',
          statusText: undefined,
        })
        if (result.conversation_id && result.conversation_id !== activeId) {
          setActiveId(result.conversation_id)
          const url = new URL(window.location.href)
          url.searchParams.set('c', result.conversation_id)
          window.history.replaceState(null, '', url)
          setActiveTitle(q.length > 60 ? `${q.slice(0, 60)}…` : q)
        }
        queryClient.invalidateQueries({ queryKey: ['conversations'] })
        abortRef.current = null
        setStreaming(false)
      }
      const pumpTokens = () => {
        const buf = tokenBufferRef.current
        if (!buf) {
          if (streamDoneRef.current) finalizeStream()
          return
        }
        // Reveal exactly CHUNK chars per tick, so the pace stays slow and steady.
        const take = Math.min(CHUNK, buf.length)
        const text = buf.slice(0, take)
        tokenBufferRef.current = buf.slice(take)
        shownRef.current += text.length
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantId
              ? { ...m, content: m.content + text, answer: m.answer + text }
              : m,
          ),
        )
        if (!tokenBufferRef.current && streamDoneRef.current) finalizeStream()
      }
      const ensurePump = () => {
        if (typeTimerRef.current === null) {
          typeTimerRef.current = window.setInterval(pumpTokens, TICK_MS)
        }
      }

      try {
        await streamAsk(
          q,
          activeId,
          {
            onStatus: (_stage, detail) => {
              updateAssistant(assistantId, { statusText: detail || 'Working…' })
            },
            onSources: (sources) => {
              updateAssistant(assistantId, {
                sources,
                statusText: `Found ${sources.length} source${sources.length === 1 ? '' : 's'}, drafting the answer…`,
              })
            },
            onToken: (text) => {
              tokenBufferRef.current += text
              ensurePump()
            },
            onDone: (result) => {
              const calculations: CalculationOut[] = result.calculations ?? []
              doneResultRef.current = {
                conversation_id: result.conversation_id,
                answer: result.answer,
                mode: result.mode,
                sources: result.sources,
                calculations,
                rate_card: result.rate_card ?? null,
                conflict: result.conflict ?? null,
                disclaimer: result.disclaimer,
              }
              // If the streamed tokens did not cover the whole answer, queue the tail.
              const accounted = shownRef.current + tokenBufferRef.current.length
              if (result.answer.length > accounted) {
                tokenBufferRef.current += result.answer.slice(accounted)
              }
              streamDoneRef.current = true
              if (!tokenBufferRef.current) {
                finalizeStream()
              } else {
                ensurePump()
              }
            },
            onError: (message) => {
              stopPump()
              updateAssistant(assistantId, {
                status: 'error',
                statusText: undefined,
                error: message || 'The answer could not be generated.',
              })
              abortRef.current = null
              setStreaming(false)
            },
          },
          controller.signal,
        )
      } catch (err) {
        stopPump()
        if (err instanceof DOMException && err.name === 'AbortError') {
          updateAssistant(assistantId, {
            status: 'stopped',
            statusText: undefined,
            error: 'Generation stopped. The answer below is partial.',
          })
        } else {
          updateAssistant(assistantId, {
            status: 'error',
            statusText: undefined,
            error:
              err instanceof Error
                ? `Could not reach the backend: ${err.message}`
                : 'Could not reach the backend.',
          })
        }
        abortRef.current = null
        setStreaming(false)
      } finally {
        // If the paced reveal is still running, leave streaming on and leave
        // the buffer alone; finalizeStream turns streaming off once the text
        // is fully shown. Only clear the buffer when no reveal is pending.
        // If the stream ended with no done event, stop the reveal and
        // leave whatever partial text was shown.
        if (typeTimerRef.current !== null && !streamDoneRef.current) {
          stopPump()
          updateAssistant(assistantId, { status: 'done', statusText: undefined })
          abortRef.current = null
          setStreaming(false)
          tokenBufferRef.current = ''
        } else if (typeTimerRef.current === null) {
          setStreaming(false)
          tokenBufferRef.current = ''
        }
      }
    },
    [activeId, streaming, queryClient, updateAssistant],
  )

  const stopStreaming = () => {
    abortRef.current?.abort()
  }

  const retryAssistant = (assistantId: string, question: string) => {
    void ask(question, assistantId)
  }

  const loadConversation = useCallback(async (id: string) => {
    setActiveId(id)
    setView('chat')
    const url = new URL(window.location.href)
    url.searchParams.set('c', id)
    window.history.replaceState(null, '', url)
    setMobileSidebarOpen(false)
    setLoadingHistory(true)
    try {
      const detail = await getConversation(id)
      setActiveTitle(detail.title)
      setMessages(storedToMessages(detail))
      setNearBottom(true)
    } catch {
      setMessages([])
    } finally {
      setLoadingHistory(false)
    }
  }, [])

  // Load the conversation from ?c= on first mount.
  useEffect(() => {
    if (activeId) void loadConversation(activeId)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const newChat = useCallback(() => {
    if (streaming) return
    setActiveId(null)
    setActiveTitle('New chat')
    setMessages([])
    setSelectedSource(null)
    setMobileSidebarOpen(false)
    setView('chat')
    const url = new URL(window.location.href)
    url.searchParams.delete('c')
    window.history.replaceState(null, '', url)
    setComposer('')
  }, [streaming])

  const selectSource = useCallback((source: SourceOut) => {
    setSelectedSource(source)
    if (window.innerWidth < 1280) setSourceDialogOpen(true)
  }, [])

  const recalculate = useCallback((question: string) => {
    setComposer(question)
    const el = document.getElementById('composer') as HTMLTextAreaElement | null
    el?.focus()
  }, [])

  const focusComposer = useCallback(() => {
    setView('chat')
    composerRef.current?.focus()
    composerRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' })
  }, [])

  const hasMessages = messages.length > 0
  const headerTitle =
    view === 'chat'
      ? activeId
        ? activeTitle
        : t.newChat
      : view === 'calculators'
        ? t.calculators
        : view === 'calendar'
          ? t.taxCalendar
          : t.whatChanged

  return (
    <div className="flex h-dvh w-full overflow-hidden bg-bg text-ink">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:z-[60] focus:rounded focus:bg-surface focus:px-3 focus:py-2 focus:text-sm focus:text-ink"
      >
        {t.skipToContent}
      </a>

      {/* Desktop sidebar */}
      <div className="hidden min-h-0 lg:flex">
        <Sidebar
          lang={lang}
          t={t}
          activeId={activeId}
          view={view}
          onSelect={(id) => void loadConversation(id)}
          onNewChat={newChat}
          onNavigate={goView}
          onBrowseRates={() => setRatesOpen(true)}
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed((v) => !v)}
          dark={dark}
          onToggleTheme={() => setDark((v) => !v)}
        />
      </div>

      {/* Mobile sidebar drawer */}
      {mobileSidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div
            className="absolute inset-0 bg-black/40"
            onClick={() => setMobileSidebarOpen(false)}
            aria-hidden="true"
          />
          <div className="absolute inset-y-0 start-0 flex">
            <Sidebar
              lang={lang}
              t={t}
              activeId={activeId}
              view={view}
              onSelect={(id) => void loadConversation(id)}
              onNewChat={newChat}
              onNavigate={goView}
              onBrowseRates={() => {
                setMobileSidebarOpen(false)
                setRatesOpen(true)
              }}
              collapsed={false}
              onToggleCollapse={() => setMobileSidebarOpen(false)}
              onCloseMobile={() => setMobileSidebarOpen(false)}
              dark={dark}
              onToggleTheme={() => setDark((v) => !v)}
            />
          </div>
        </div>
      )}

      {/* Main column */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center gap-2 border-b border-border bg-surface px-3 py-2.5 sm:px-5">
          <Button
            variant="ghost"
            size="icon"
            className="lg:hidden"
            onClick={() => setMobileSidebarOpen(true)}
            aria-label={t.openMenu}
          >
            <Menu className="size-5" aria-hidden="true" />
          </Button>
          <h1 className="min-w-0 flex-1 truncate font-serif text-lg font-semibold leading-tight text-ink">
            {headerTitle}
          </h1>
          {health && (
            <span
              className="hidden items-center gap-1.5 rounded-full border border-border bg-bg px-2.5 py-1 text-xs text-muted sm:flex"
              title={`Backend: ${health.chunks} chunks, ${health.rate_rows} rate rows, Groq ${health.groq}`}
            >
              <span className="size-2 rounded-full bg-computed" aria-hidden="true" />
              {t.lawLoaded}
            </span>
          )}
          {healthError && (
            <span className="hidden items-center gap-1.5 rounded-full border border-error/40 bg-surface px-2.5 py-1 text-xs text-error sm:flex">
              <WifiOff className="size-3.5" aria-hidden="true" />
              {t.backendUnreachable}
            </span>
          )}
          <div
            className="flex items-center rounded-lg border border-border bg-bg p-0.5"
            role="group"
            aria-label={t.language}
          >
            <Languages className="ms-1.5 size-4 text-faint" aria-hidden="true" />
            {(['en', 'ur'] as const).map((l) => (
              <button
                key={l}
                type="button"
                onClick={() => setLang(l)}
                aria-pressed={lang === l}
                className={`rounded-md px-2.5 py-1 text-xs font-semibold transition-colors focus-visible:outline-2 focus-visible:outline-focus ${
                  lang === l ? 'bg-primary text-white' : 'text-muted hover:text-ink'
                }`}
              >
                {l === 'en' ? 'EN' : 'اردو'}
              </button>
            ))}
          </div>
          <Button
            variant="ghost"
            size="icon"
            onClick={() => setDark((v) => !v)}
            aria-label={dark ? t.switchToLight : t.switchToDark}
            className="lg:hidden"
          >
            {dark ? <Sun className="size-5" aria-hidden="true" /> : <Moon className="size-5" aria-hidden="true" />}
          </Button>
        </header>

        {healthError && (
          <div className="border-b border-error/40 bg-warn-bg px-4 py-2 text-sm text-warn-text">
            {t.backendUnreachableNote}
          </div>
        )}

        <main id="main" className="relative flex min-h-0 flex-1 flex-col">
          <div
            ref={scrollRef}
            onScroll={handleScroll}
            className="min-h-0 flex-1 overflow-y-auto overscroll-contain"
            aria-label={view === 'chat' ? 'Conversation' : headerTitle}
          >
            {view === 'calculators' ? (
              <Calculators lang={lang} />
            ) : view === 'calendar' ? (
              <TaxCalendar lang={lang} />
            ) : view === 'changes' ? (
              <WhatChanged lang={lang} />
            ) : !hasMessages && !loadingHistory ? (
              <EmptyState
                lang={lang}
                t={t}
                onNavigate={goView}
                onStartChat={focusComposer}
              />
            ) : loadingHistory ? (
              <div className="mx-auto max-w-3xl px-4 py-10">
                <p className="text-sm text-faint">{t.loadingConversation}</p>
              </div>
            ) : (
              <div className="mx-auto w-full max-w-3xl px-4 pb-6 pt-2 sm:px-6">
                {/* Brand mark at the top of the thread */}
                <div className="flex flex-col items-center pb-2 pt-4 text-center">
                  <img
                    src="/bab-e-khyber-gate.png"
                    alt="Bab-e-Khyber gate with Hisaab Kitaab written in calligraphy"
                    className="w-44"
                  />
                </div>
                {messages.map((m) =>
                  m.role === 'user' ? (
                    <div key={m.id} className="flex justify-end py-2">
                      <div className="max-w-[85%] rounded-2xl rounded-br-md bg-user px-4 py-2.5 text-[16px] leading-relaxed text-ink">
                        {m.content}
                      </div>
                    </div>
                  ) : (
                    <AssistantMessage
                      key={m.id}
                      lang={lang}
                      t={t}
                      data={m}
                      streaming={m.status === 'streaming'}
                      statusText={m.statusText}
                      error={m.status === 'error' || m.status === 'stopped' ? m.error : null}
                      onSelectSource={selectSource}
                      onRetry={
                        m.status !== 'streaming'
                          ? () => retryAssistant(m.id, m.question)
                          : undefined
                      }
                      onFollowUp={(q) => void ask(q)}
                      onRecalculate={recalculate}
                      onBrowseRates={() => setRatesOpen(true)}
                      selectedSourceId={selectedSource?.id ?? null}
                    />
                  ),
                )}
              </div>
            )}
          </div>

          {view === 'chat' && showJump && (
            <button
              type="button"
              onClick={() => scrollToBottom(true)}
              className="absolute bottom-24 left-1/2 z-10 flex -translate-x-1/2 items-center gap-1.5 rounded-full border border-border bg-surface px-3 py-1.5 text-sm text-ink shadow-md transition-colors hover:border-primary/50 focus-visible:outline-2 focus-visible:outline-focus"
            >
              <ArrowDown className="size-4" aria-hidden="true" />
              {t.jumpToLatest}
            </button>
          )}

          {view === 'chat' && (
            <Composer
              value={composer}
              onChange={setComposer}
              onSend={() => void ask(composer)}
              onStop={stopStreaming}
              streaming={streaming}
              disabled={loadingHistory}
              placeholder={t.composerPlaceholder}
              hint={t.composerHint}
              sendLabel={t.sendQuestion}
              stopLabel={t.stopGenerating}
              inputRef={composerRef}
            />
          )}
        </main>
      </div>

      {/* Right source panel, wide screens only */}
      {selectedSource && (
        <RightPanel source={selectedSource} onClose={() => setSelectedSource(null)} />
      )}

      {/* Narrow-screen source viewer */}
      {sourceDialogOpen && selectedSource && (
        <div
          className="fixed inset-0 z-50 flex items-end justify-center bg-black/40 p-0 sm:items-center sm:p-4 xl:hidden"
          role="dialog"
          aria-modal="true"
          aria-label="Source passage"
          onClick={(e) => {
            if (e.target === e.currentTarget) setSourceDialogOpen(false)
          }}
        >
          <div className="max-h-[85vh] w-full max-w-xl overflow-y-auto rounded-t-xl border border-border bg-surface p-4 shadow-xl sm:rounded-xl">
            <div className="flex items-start justify-between gap-3">
              <p className="flex items-start gap-2 text-sm font-semibold leading-snug text-ink">
                <FileText className="mt-0.5 size-4 shrink-0 text-muted" aria-hidden="true" />
                {selectedSource.document}
                {selectedSource.section ? `, ${selectedSource.section}` : ''}
              </p>
              <Button
                variant="ghost"
                size="icon"
                onClick={() => setSourceDialogOpen(false)}
                aria-label="Close source"
              >
                <X className="size-5" aria-hidden="true" />
              </Button>
            </div>
            <p className="mt-1 text-xs text-faint">
              Source {selectedSource.n} · Page {selectedSource.page}
            </p>
            <blockquote className="mt-3 border-s-4 border-primary bg-quote-bg px-3 py-2.5 font-serif text-[15.5px] leading-relaxed text-ink">
              {selectedSource.excerpt}
            </blockquote>
            <p className="mt-3 text-xs leading-relaxed text-muted">
              {selectedSource.reference}
            </p>
          </div>
        </div>
      )}

      <RatesPanel
        open={ratesOpen}
        onClose={() => setRatesOpen(false)}
        onAskAbout={(q) => {
          setRatesOpen(false)
          void ask(q)
        }}
      />

      <div aria-live="polite" className="sr-only">
        {streaming ? 'Answer is being generated.' : ''}
      </div>
    </div>
  )
}
