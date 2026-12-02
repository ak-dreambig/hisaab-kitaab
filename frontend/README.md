# Hisaab Kitaab — KPRA Assistant (React UI)

Desktop-first React website for the KPRA RAG assistant, branded **Hisaab
Kitaab** ("حساب کتاب", accounts/books) with "KPRA Assistant" underneath.
Ask questions about Khyber Pakhtunkhwa sales tax on services and get answers
with legal citations and computed tax rates. The LLM never computes a
number: every figure comes from the backend's deterministic rate table and
is rendered in a RateResultCard labelled "Calculated, not AI-generated".
"Not an official KPRA website" is stated in the sidebar footer.

## Branding

- Hero (empty state): the Bab-e-Khyber gate from the user-supplied artwork,
  cropped to the gate only (`public/bab-e-khyber-gate.png`, background
  removed to transparent, baked-in "باب خیبر" calligraphy and the artist
  signature cropped out; the bridge plaque's tiny script is covered with a
  plain gold plaque). Below it the name "حساب کتاب" rendered as real text
  in Noto Nastaliq Urdu, navy `#1E3A8A`, then "HISAAB KITAAB" in gold,
  "KPRA Assistant", "Khyber Pakhtunkhwa Sales Tax on Services" and the
  explanation line. Cutout builder: `/tmp/make_gate_cutout.py`.
- Sidebar header + assistant messages: a clean original SVG gate monogram
  (`src/components/BabEKhyberLogo.tsx`, two towers + arch + flag, navy/gold;
  NOT the reference photo, NOT KPRA's official logo). Favicon is the same
  mark (`public/favicon.svg`). Tab title: "Hisaab Kitaab — KPRA Assistant".
- Feature tiles on the hero (each navigates): Start a Chat (focuses the
  composer), Calculators, Tax Calendar, What Changed in Finance Act 2026.
  No rate-table tile and no WhatsApp share (dropped by the user).
- Urdu toggle (EN / اردو) in the header: full interface translation in
  `src/lib/i18n.ts`, proper RTL (`dir=rtl` on `<html>`, logical Tailwind
  properties in the components touched), Noto Nastaliq Urdu font, choice
  persisted in localStorage (`hisaab-lang`). Answers stay in English (the
  law, citations and figures are English) and the UI says so in Urdu mode.
  Starters and follow-up chips show Urdu text but send the English
  question, so retrieval still works.

## Features

- **Calculators** (`src/components/Calculators.tsx`, sidebar + hero tile):
  five standalone calculators over `POST /api/v1/calculate`, no chat needed:
  restaurant bill (amount + card/cash + corporate), withholding (amount +
  case: general 50%, advertisement / unregistered / government /
  reduced-rate 100%, exempt telecom/banking/courier 0%), late-return
  penalty (days), late-deposit penalty (tax + first-miscalculation toggle),
  default surcharge (tax + months + fraud toggle). Each result is the same
  green "Calculated, not AI-generated" card as in chat. Backend fix that
  came with it: `withholding_rate()` in `rag/rate_table.py` now returns
  100% (para 5) for reduced-rate services, which the Regulation covers but
  the function missed.
- **Tax calendar** (`src/components/TaxCalendar.tsx`): next pay-by-15th and
  file-by-18th deadlines computed from today's date, with the tax period
  each belongs to, days-left countdowns, and the next three cycles. Note
  that rates change every July.
- **What changed in Finance Act 2026** (`src/components/WhatChanged.tsx`):
  seven verified changes only (standard rate stays 15%, restaurant card 6%
  / cash standard, serial 44 ADP projects, serial 45 online trading 5%,
  s.53 penalty table substituted with Rs 10,000 late return, new s.34A
  e-invoicing, new s.70A Tribunal over Rs 5m), each with its source.
  Facts come from `rag/rate_table_verify.md` and `RAG-PLAN.md` only.
- **Wording fixes (2026-12-01):** (a) the late-return card no longer shows
  "Rs 20" for days: `RateResultCard` formats by input key (`days_late` →
  "20 days", `months_late` → "3 months", money keys → "Rs …"). (b) the
  internal "[DETERMINISTIC FACT …]" label can no longer appear in an
  answer: the prompt label became "Verified figure" with a system-prompt
  rule never to echo it (`rag/llm_groq.py`, `rag/ask.py`,
  `backend/services.py`), the backend strips any bracketed/bare marker
  before returning (`services.py: strip_fact_markers`), and the frontend
  strips it again at render time (`lib/citations.ts`).

## Stack

Vite + React 19 + TypeScript + Tailwind CSS v4 + shadcn/ui (copy-in Button;
the shadcn CLI hung on this machine, so the Button source was added manually
from the same component) + TanStack Query (REST GETs only) + react-markdown
+ remark-gfm + lucide-react. Fonts are self-hosted via @fontsource
(Inter + Source Serif 4 + Noto Nastaliq Urdu).

## Stack

Vite + React 19 + TypeScript + Tailwind CSS v4 + shadcn/ui (copy-in Button;
the shadcn CLI hung on this machine, so the Button source was added manually
from the same component) + TanStack Query (REST GETs only) + react-markdown
+ remark-gfm + lucide-react. Fonts are self-hosted via @fontsource
(Inter + Source Serif 4).

## Start

```bash
# 1. Backend first (serves the RAG API on :8000)
~/workspace/kpra-rag/backend/run.sh

# 2. This frontend (dev server on :5173, /api proxied to :8000)
cd ~/workspace/kpra-rag/frontend
npm install
npm run dev
# http://127.0.0.1:5173/
```

Production build: `npm run build` (output in `dist/`). Local dev only —
nothing here is deployed.

## Design

Locked tokens and component rules live in
`~/workspace/custom-skills/kpra-ui/SKILL.md` (the authority for this UI):
navy `#1E3A8A`, gold `#B45309`, emerald `#059669` on `#ECFDF5` for computed
results only, light-first with a dark-mode toggle, centred `max-w-3xl`
column, collapsible 288px history sidebar, right source panel at ≥1280px.

## How it talks to the backend

- `POST /api/v1/ask/stream` — SSE via `fetch()` + `ReadableStream` +
  `AbortController` (never `EventSource`). Events: `status` (named pipeline
  stage) → `sources` → `token` → `done`/`error`. Sources arrive before the
  first token.
- `POST /api/v1/ask` — REST fallback (same shape).
- `POST /api/v1/calculate` — deterministic, no LLM (used by the rate
  browser's "Ask about this rate" flow through `/ask`, not directly).
- `GET /api/v1/rates`, `/api/v1/conversations`, `/api/v1/health` — TanStack
  Query.
- `src/lib/api.ts` is the client; `src/lib/citations.ts` validates every
  `[N]` marker against the retrieved sources and strips unmapped ones.

## Verified end to end (2026-12-01)

- Restaurant card question: RateResultCard shows **Rs 6,000.00** at 6%
  (Rs 100,000 × 6%), citation Second Schedule serial 2(iii), law as of
  2026-05-13.
- 20-day late return: calculation card shows **Rs 10,000** (s.53 serial 4),
  and the prose agrees — the pre-2026 Rs 9,000 table is superseded and no
  longer surfaces.
- `tsc -b` clean, `npm run build` succeeds, dev server serves at :5173 with
  the Vite proxy reaching the backend.

## Verified end to end — rebrand round (2026-12-01)

Playwright screenshots in `~/workspace/kpra-rag/shots/` (script
`/tmp/shots3.js`, all checks green, exit 0):

- `10-hero-desktop.png` — hero: cropped gate, "حساب کتاب" in navy
  Nastaliq, HISAAB KITAAB in gold, KPRA Assistant, explanation, 4 feature
  tiles, 5 starters, composer.
- `11-urdu.png` — Urdu toggle on: full RTL, sidebar on the right,
  Nastaliq chrome, `dir=rtl` on `<html>`.
- `12-calculator-restaurant.png` — restaurant calculator, Rs 100,000 card
  = **Rs 6,000.00** at 6%.
- `13-calculator-withholding.png` — withholding calculator, advertisement
  = **100% (para 5) = Rs 100,000.00**.
- `14-tax-calendar.png` — next deadlines 15 Dec 2026 (pay, Nov period) and
  18 Dec 2026 (file), plus the next three cycles.
- `15-what-changed.png` — Finance Act 2026 changes with sources.
- `16-chat-restaurant.png` — chat answer with rate card Rs 6,000.00, no
  "9,000", no "DETERMINISTIC FACT".
- `17-chat-penalty.png` — penalty answer Rs 10,000, card input reads
  "20 days" (never "Rs 20"), no "9,000", no "DETERMINISTIC FACT".
- `18-hero-mobile.png` — hero at 375px.

Live API checks after the final restart: `/api/v1/health` ok (1,102 chunks,
85 rate rows); restaurant card calculation Rs 6,000.00; penalty prose via
`/api/v1/ask` contains no marker and no 9,000.

## Known limits

- No live-browser visual check was possible from the build environment;
  verify the layout at 1280px and 375px in a real browser before calling
  the UI finished.
- The stream chunks a finished Groq answer in word groups (the backend does
  not use true Groq token streaming yet), so the first token arrives after
  the Groq round-trip; the named pipeline status covers the wait.
- Conversations are in-memory on the backend (lost on restart).
- The shadcn CLI hung during `add`; only the Button component is copied in
  so far. If more shadcn components are needed, add them by hand from
  https://ui.shadcn.com/docs/components or retry the CLI.
