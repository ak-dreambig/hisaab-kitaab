import { useMemo, useState } from 'react'
import {
  Calculator,
  CalendarDays,
  MessageSquare,
  Moon,
  Newspaper,
  PanelLeftClose,
  Pencil,
  Plus,
  Search,
  Sun,
  Table2,
  Trash2,
  X,
} from 'lucide-react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import type { ConversationOut } from '@/lib/api'
import {
  deleteConversation,
  listConversations,
  renameConversation,
} from '@/lib/api'
import type { Lang, Strings } from '@/lib/i18n'
import type { View } from '@/lib/views'
import { Button } from '@/components/ui/button'

export type AppView = 'chat' | View

function groupLabel(iso: string, t: Strings): string {
  const d = new Date(iso)
  const now = new Date()
  const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const diffDays = Math.floor(
    (startOfToday.getTime() - new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime()) /
      86_400_000,
  )
  if (diffDays <= 0) return t.today
  if (diffDays <= 7) return t.prev7Days
  return t.older
}

export function Sidebar({
  lang,
  t,
  activeId,
  view,
  onSelect,
  onNewChat,
  onNavigate,
  onBrowseRates,
  collapsed,
  onToggleCollapse,
  onCloseMobile,
  dark,
  onToggleTheme,
}: {
  lang: Lang
  t: Strings
  activeId: string | null
  view: AppView
  onSelect: (id: string) => void
  onNewChat: () => void
  onNavigate: (view: AppView) => void
  onBrowseRates: () => void
  collapsed: boolean
  onToggleCollapse: () => void
  onCloseMobile?: () => void
  dark: boolean
  onToggleTheme: () => void
}) {
  const queryClient = useQueryClient()
  const [search, setSearch] = useState('')
  const [renamingId, setRenamingId] = useState<string | null>(null)
  const [renameValue, setRenameValue] = useState('')
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null)

  const { data: conversations = [], isLoading } = useQuery({
    queryKey: ['conversations'],
    queryFn: listConversations,
    staleTime: 30_000,
  })

  const rename = useMutation({
    mutationFn: ({ id, title }: { id: string; title: string }) =>
      renameConversation(id, title),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['conversations'] })
      setRenamingId(null)
    },
  })
  const remove = useMutation({
    mutationFn: (id: string) => deleteConversation(id),
    onSuccess: (_data, id) => {
      queryClient.invalidateQueries({ queryKey: ['conversations'] })
      setConfirmDeleteId(null)
      if (id === activeId) onNewChat()
    },
  })

  const groups = useMemo(() => {
    const filtered = conversations.filter((c) =>
      c.title.toLowerCase().includes(search.trim().toLowerCase()),
    )
    const map = new Map<string, ConversationOut[]>()
    for (const c of filtered) {
      const g = groupLabel(c.updated_at, t)
      if (!map.has(g)) map.set(g, [])
      map.get(g)!.push(c)
    }
    return [t.today, t.prev7Days, t.older].flatMap((g) =>
      map.has(g) ? [{ label: g, items: map.get(g)! }] : [],
    )
  }, [conversations, search, t])

  const navItems: { id: View; icon: typeof Calculator; label: string }[] = [
    { id: 'calculators', icon: Calculator, label: t.calculators },
    { id: 'calendar', icon: CalendarDays, label: t.taxCalendar },
    { id: 'changes', icon: Newspaper, label: t.whatChanged },
  ]

  const navButton = (id: View, icon: typeof Calculator, label: string) => {
    const Icon = icon
    const active = view === id
    return (
      <Button
        key={id}
        variant="ghost"
        className={`w-full justify-start ${active ? 'bg-primary/10 font-medium text-ink' : ''}`}
        onClick={() => onNavigate(id)}
        aria-current={active ? 'true' : undefined}
      >
        <Icon className="size-4" aria-hidden="true" />
        {label}
      </Button>
    )
  }

  if (collapsed) {
    return (
      <aside className="hidden h-full w-14 shrink-0 flex-col items-center border-r border-border bg-surface py-3 lg:flex">
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggleCollapse}
          aria-label={t.expandSidebar}
          title={t.expandSidebar}
        >
          <Plus className="size-5" aria-hidden="true" />
        </Button>
        {navItems.map(({ id, icon: Icon, label }) => (
          <Button
            key={id}
            variant="ghost"
            size="icon"
            onClick={() => onNavigate(id)}
            aria-label={label}
            title={label}
            className={`mt-2 ${view === id ? 'bg-primary/10 text-primary' : ''}`}
          >
            <Icon className="size-5" aria-hidden="true" />
          </Button>
        ))}
        <Button
          variant="ghost"
          size="icon"
          onClick={onBrowseRates}
          aria-label={t.browseRates}
          title={t.browseRates}
          className="mt-2"
        >
          <Table2 className="size-5" aria-hidden="true" />
        </Button>
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggleTheme}
          aria-label={dark ? t.switchToLight : t.switchToDark}
          title={dark ? t.switchToLight : t.switchToDark}
          className="mt-auto"
        >
          {dark ? <Sun className="size-5" aria-hidden="true" /> : <Moon className="size-5" aria-hidden="true" />}
        </Button>
      </aside>
    )
  }

  return (
    <aside className="flex h-full w-72 shrink-0 flex-col border-r border-border bg-surface">
      <div className="border-b border-border px-4 pb-3 pt-4">
        <div className="flex items-start justify-between gap-2">
          <button
            type="button"
            onClick={onNewChat}
            aria-label={t.newChat}
            title={t.newChat}
            className="flex min-w-0 items-center gap-2.5 rounded-lg text-start focus-visible:outline-2 focus-visible:outline-focus"
          >
            <img
              src="/bab-e-khyber-gate.png"
              alt="Bab-e-Khyber gate"
              width={48}
              height={26}
              className="shrink-0"
            />
            <span
              className="block font-serif text-xl font-semibold leading-tight text-ink"
              style={
                lang === 'ur'
                  ? { fontFamily: "'Jameel Noori Nastaleeq', 'Noto Nastaliq Urdu', 'Noto Naskh Arabic', serif", lineHeight: 1.9 }
                  : undefined
              }
            >
              {lang === 'ur' ? 'حساب کتاب' : 'Hisaab Kitaab'}
            </span>
          </button>
          <div className="flex shrink-0 items-center">
            {onCloseMobile && (
              <Button
                variant="ghost"
                size="icon"
                onClick={onCloseMobile}
                aria-label={t.closeSidebar}
                className="lg:hidden"
              >
                <X className="size-5" aria-hidden="true" />
              </Button>
            )}
            <Button
              variant="ghost"
              size="icon"
              onClick={onToggleCollapse}
              aria-label={t.collapseSidebar}
              title={t.collapseSidebar}
              className="hidden lg:inline-flex"
            >
              <PanelLeftClose className="size-5" aria-hidden="true" />
            </Button>
          </div>
        </div>
        <p className="mt-1 text-xs leading-relaxed text-faint">{t.brandTagline}</p>
        <div className="mt-1 h-0.5 w-full rounded bg-gold-border/70" aria-hidden="true" />
        <Button
          onClick={onNewChat}
          className="mt-3 w-full bg-primary text-white hover:bg-primary-deep"
        >
          <Plus className="size-4" aria-hidden="true" />
          {t.newChat}
        </Button>
        <div className="relative mt-3">
          <Search
            className="pointer-events-none absolute start-2.5 top-1/2 size-4 -translate-y-1/2 text-faint"
            aria-hidden="true"
          />
          <label htmlFor="history-search" className="sr-only">
            {t.searchConversations}
          </label>
          <input
            id="history-search"
            name="history-search"
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder={t.searchConversations}
            autoComplete="off"
            className="w-full rounded-lg border border-border bg-bg py-2 pe-3 ps-8 text-sm text-ink placeholder:text-faint focus:border-primary/60 focus:ring-1 focus:ring-primary/40"
          />
        </div>
      </div>

      <div className="border-b border-border px-2 py-2">
        {navItems.map(({ id, icon, label }) => navButton(id, icon, label))}
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-2 py-2">
        {isLoading && (
          <p className="px-2 py-3 text-sm text-faint">{t.loadingConversations}</p>
        )}
        {!isLoading && groups.length === 0 && (
          <p className="px-2 py-3 text-sm leading-relaxed text-faint">
            {search.trim() ? t.noConversationsMatch : t.noConversations}
          </p>
        )}
        {groups.map((group) => (
          <div key={group.label} className="mb-3">
            <p className="px-2 pb-1 pt-1 text-xs font-semibold text-faint">
              {group.label}
            </p>
            <ul className="space-y-0.5">
              {group.items.map((c) => (
                <li key={c.id} className="group relative">
                  {renamingId === c.id ? (
                    <form
                      onSubmit={(e) => {
                        e.preventDefault()
                        if (renameValue.trim()) {
                          rename.mutate({ id: c.id, title: renameValue.trim() })
                        } else {
                          setRenamingId(null)
                        }
                      }}
                      className="flex items-center gap-1 rounded-lg border border-primary/50 bg-bg px-2 py-1.5"
                    >
                      <label htmlFor={`rename-${c.id}`} className="sr-only">
                        {t.renameWord}
                      </label>
                      <input
                        id={`rename-${c.id}`}
                        value={renameValue}
                        onChange={(e) => setRenameValue(e.target.value)}
                        autoFocus
                        className="min-w-0 flex-1 bg-transparent text-sm text-ink"
                      />
                      <Button type="submit" size="sm" variant="ghost">
                        {t.save}
                      </Button>
                    </form>
                  ) : (
                    <div
                      className={`flex items-center gap-1 rounded-lg pe-1 ${
                        activeId === c.id
                          ? 'bg-primary/10 text-ink'
                          : 'hover:bg-bg'
                      }`}
                    >
                      <button
                        type="button"
                        onClick={() => onSelect(c.id)}
                        className="flex min-w-0 flex-1 items-center gap-2 px-2 py-2 text-start text-sm text-ink"
                        aria-current={activeId === c.id ? 'true' : undefined}
                      >
                        <MessageSquare
                          className="size-4 shrink-0 text-faint"
                          aria-hidden="true"
                        />
                        <span className="min-w-0 flex-1 truncate">{c.title}</span>
                      </button>
                      <span className="hidden shrink-0 items-center group-hover:flex">
                        <Button
                          variant="ghost"
                          size="icon"
                          className="size-7"
                          onClick={() => {
                            setRenamingId(c.id)
                            setRenameValue(c.title)
                          }}
                          aria-label={`${t.renameWord} "${c.title}"`}
                          title={t.renameWord}
                        >
                          <Pencil className="size-3.5" aria-hidden="true" />
                        </Button>
                        {confirmDeleteId === c.id ? (
                          <Button
                            variant="ghost"
                            size="sm"
                            className="h-7 text-error"
                            onClick={() => remove.mutate(c.id)}
                          >
                            {t.deleteConfirm}
                          </Button>
                        ) : (
                          <Button
                            variant="ghost"
                            size="icon"
                            className="size-7"
                            onClick={() => setConfirmDeleteId(c.id)}
                            aria-label={`${t.deleteWord} "${c.title}"`}
                            title={t.deleteWord}
                          >
                            <Trash2 className="size-3.5" aria-hidden="true" />
                          </Button>
                        )}
                      </span>
                    </div>
                  )}
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>

      <div className="border-t border-border p-2">
        <Button variant="ghost" className="w-full justify-start" onClick={onBrowseRates}>
          <Table2 className="size-4" aria-hidden="true" />
          {t.browseRates}
        </Button>
        <Button variant="ghost" className="w-full justify-start" onClick={onToggleTheme}>
          {dark ? (
            <Sun className="size-4" aria-hidden="true" />
          ) : (
            <Moon className="size-4" aria-hidden="true" />
          )}
          {dark ? t.lightMode : t.darkMode}
        </Button>
        <p className="px-2 pb-1 pt-2 text-[11px] leading-relaxed text-faint">
          {t.emptyDisclaimer}
        </p>
      </div>
    </aside>
  )
}
