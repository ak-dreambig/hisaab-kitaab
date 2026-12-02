# Messy-prompt retrieval evaluation

Date: 2026-12-03. Read-only evaluation: no retrieval default was changed,
nothing was pushed or deployed.

## Why this exists

The formal 25-question eval flatters TF-IDF (TF-IDF 25/25, blend 24/25,
dense 21/25), because those questions are written in formal legal words.
Real users type generalised, messy prompts. Aimal's own example,
"hello how much tax on 1 lac resturant bill", broke TF-IDF before the
normalisation fix. This eval asks which retrieval mode actually wins on
messy prompts.

Test set: `messy_prompts.json` (15 prompts). Method: `messy_eval.py`
runs `Retriever.search` in tfidf, blend and dense modes (k=5) and scores
whether the chunk the answer must cite is in the top 5. A hit needs the
correct printing: Second Schedule windows must come from the pp.70-98
printing; the p.99 reprint carries superseded figures and does NOT count.
s.9 / s.53 hits must be the KPSTSA-2022-2026 Act section, not the
same-numbered Regulation section. The deterministic column is the
rate-table layer (`rate_table.lookup`, `restaurant_payment_split`,
`prior_service_context`): whether the correct rate row is found even
when retrieval misses.

## Results

| # | Prompt | Correct answer | TF-IDF | Blend | Dense | Deterministic |
|---|--------|---------------|--------|-------|-------|---------------|
| M01 | hello how much tax on 1 lac resturant bill | Rs 6,000 card / Rs 15,000 cash, serial 2(ii)/(iii) | HIT r2 | miss | miss | SAVED, row 2(ii) |
| M02 | What is the rate if I pay in cash? (follow-up to M01) | 15% for restaurants in cash (s.9) | HIT r1 | HIT r1 | HIT r2 | SAVED, row s.9 |
| M03 | how much tax on 2 lakh hotel bill | 6% card / 15% cash, serial 2 | HIT r1 | HIT r2 | HIT r2 | SAVED, row 2(ii) |
| M04 | restraunt tax cash | 15% cash (serial 2 + s.9) | HIT r1 | HIT r1 | HIT r2 | SAVED, row s.9 |
| M05 | restaurant tax cash | 15% cash (serial 2 + s.9) | HIT r1 | HIT r1 | HIT r2 | SAVED, row s.9 |
| M06 | hotel bill card | 6% card, serial 2(ii)/(iii) | HIT r1 | HIT r1 | HIT r1 | SAVED, row 2(ii)/(iii) |
| M07 | how much tax do I pay | Standard rate 15% (s.9) | miss | HIT r2 | HIT r2 | no |
| M08 | I run a small shop what tax | Standard rate 15% (s.9) | miss | HIT r5 | miss | no |
| M09 | tax on my bill | Standard rate 15% (s.9) | miss | HIT r4 | HIT r5 | no |
| M10 | mera restaurant ka bill 50000 ka hai kitna tax lagega | 6% card / 15% cash, serial 2 | HIT r1 | HIT r2 | miss | SAVED, row 2(ii) |
| M11 | software house ko kitna tax dena hai | 5% IT services (serial 12) | HIT r3 | HIT r2 | miss | SAVED, row 12 |
| M12 | late return penalty kitna hai | Rs 10,000 per period (s.53) | miss | HIT r3 | HIT r1 | no |
| M13 | how much penalty if I file return late | Rs 10,000 per period (s.53) | miss | HIT r2 | HIT r2 | no |
| M14 | telecom bill tax | 19.5% telecom (serial 1) | HIT r2 | HIT r3 | HIT r1 | SAVED, row 1 |
| M15 | beauty salon tax rate | 5% beauty salons (serial 4) | miss | HIT r2 | HIT r2 | SAVED, row 4 |

Totals (n=15): **TF-IDF 9/15, blend 14/15, dense 11/15.**
Deterministic rate-table saves: 10/15.

## Headline

**Blend wins on messy prompts, 14/15, against TF-IDF 9/15 and dense 11/15.**
The formal eval had it backwards for real user input.

Coverage by at least one layer (retrieval hit OR deterministic rate row):
- TF-IDF + deterministic: 10/15. Five prompts are covered by neither
  layer (M07, M08, M09, M12, M13): vague prompts and the late-return
  penalty. Those are the ones that produce a wrong or hedged answer live.
- **Blend + deterministic: 15/15.** Nothing is uncovered. The one
  blend miss (M01) is saved by the deterministic rate card.

## What each mode gets wrong

- TF-IDF misses exactly the messy categories: vague prompts with no
  service named (M07, M08, M09), the penalty questions (M12, M13, where
  it retrieves penalty-adjacent sections s.55/s.54 instead of the s.53
  part with the figure), and the synonym prompt M15 ("salon" is not in
  the serial-4 text, which says "beauty parlors").
- Dense alone misses M01, M08, M10, M11. M10/M11 are Roman Urdu: the
  English-trained embeddings handle the English words but the Roman
  Urdu words add noise, while TF-IDF plus normalisation matches the
  service token exactly.
- Blend misses only M01. The cause is a data quirk, not the mode: the
  p.99 reprint of the Second Schedule is marked `current` in
  chunks.jsonl, and dense scores the near-duplicate p.99 windows above
  the p.70 windows. The diversity cap (max 2 chunks per section) is
  then exhausted by the reprint, so the correct p.70 window never
  appears. TF-IDF still hits M01 at rank 2 because it ranks p.99
  first and p.70 second. Fixing the p.99 status to superseded (a data
  fix, chunk files were not touched here) would fix M01 for blend too.
- M08 blend hit at rank 5 is fragile, barely inside the top 5.
- M02 raw (no prior turn) hits s.9 in all modes (r5/r3/r4), but only
  because search() injects s.9 for questions containing rate/percent/
  cash/standard. That is the injection, not ranking. With the prior
  question resolved in (the live behaviour), M02 hits at r1/r1/r2.

## Hosting: can dense run on the Render free tier?

The embedding model is `sentence-transformers/all-MiniLM-L6-v2`
(384-dim, 88 MB on disk). The 1,102 chunk embeddings are already
stored in `rag/embeddings.npz` (1.5 MB), so only the query needs
encoding at request time. Measured on this VM:

| Step | Peak RSS |
|------|----------|
| Plain Python | 9 MB |
| After `import torch` (CUDA build in this venv) | 497 MB |
| After loading MiniLM | 816 MB |
| TF-IDF-only backend (`Retriever()`, no torch) | 195-200 MB |
| One warm query encode | 0.01 s (first encode 0.44 s, model load 3.3 s, torch import 7.6 s) |

Render free tier is 512 MB RAM. The live TF-IDF backend already uses
about 200 MB. Adding sentence-transformers would put the process at
about 800 MB with the local torch build, and around 600 MB even with a
CPU-only torch build. **It cannot run on the Render free tier.**
`backend/requirements-render.txt` already excludes sentence-transformers
for exactly this reason.

Two ways to get the query vector without torch on Render:
- Hugging Face Inference API, same MiniLM model, same 384-dim vectors,
  so the stored chunk embeddings are used as-is. Free tier, one HTTP
  call per query. Caveat: both HF endpoints timed out at 30 s from
  this VM, so it could not be verified from here; Render's network may
  differ, and the free API can be slow to wake.
- ONNX Runtime: the MiniLM model exported to ONNX is about 23 MB and
  onnxruntime adds roughly 100 MB RSS, so the whole backend would sit
  around 300 MB, inside the 512 MB tier. No API key, no network call,
  millisecond latency. It needs a one-time export plus a small
  tokenize, mean-pool and normalise path.

## Recommendation (one)

**Switch the live retrieval mode to blend, with the query encoded by
ONNX Runtime on Render.** Blend measured 14/15 on messy prompts
against 9/15 for TF-IDF, and with the deterministic rate-table layer
it covers 15/15, while TF-IDF plus the same layer leaves 5/15
uncovered. ONNX is the only semantic option that fits the 512 MB free
tier self-contained: no torch, no API key, no per-query network call,
and the existing MiniLM chunk embeddings are reused unchanged. If the
ONNX export proves troublesome, the fallback is the Hugging Face
Inference API for the same model, but it is unverified from here and
adds a network dependency with cold starts. Do not switch the mode
until the query encoding path is live on Render: blend without a query
vector silently falls back to TF-IDF inside `search()`, so a failed
encoding would just reproduce today's behaviour.

## Chatbot behaviour: act like a chatbot, not fetch-and-dump

Aimal's example: typing just "tax" returned a raw dump of 5 regulation
excerpts. A good chatbot asks what tax he wants to know about. Two
changes, both proposed here and NOT wired into the live path.

### 1. Tuned system prompt (draft for `rag/llm_groq.py`)

Replaces the current `SYSTEM_PROMPT`. Keeps every grounding rule
(cite, never invent, conditions with rates, plain numbers, no LaTeX,
disclaimer) and adds tone and behaviour: answer in its own words, never
dump excerpts, ask a short clarifying question when the question is too
vague, greet naturally.

```python
SYSTEM_PROMPT = """You are Hisaab Kitaab, a friendly helper for Khyber Pakhtunkhwa sales
tax on services. Talk like a helpful person, not a legal document: warm,
plain and short. Answer only from the source chunks given to you.
1. Put the answer in your own words. Never paste raw excerpts or long
   quotes from the sources, and never list five chunks when one short
   answer will do. Cite the source of each figure briefly, in brackets,
   using its reference string exactly.
2. Never invent a rate, threshold, amount, date, section number or
   deadline. If the chunks do not contain what was asked for, say so
   plainly and ask what would help.
3. If the chunks disagree on a rate, say they disagree, give both, and
   note the effective dates that explain the difference. Never pick one
   silently.
4. Rates have conditions (corporate or non-corporate, card or cash,
   approval date, place of supply). State the condition with the rate,
   never the rate alone.
5. If the question is too vague to answer, for example a single word or
   a topic with no service named, do not guess and do not dump sources.
   Ask one short question instead, such as which service it is about
   and whether they want a rate, a deadline or something else.
6. If someone just greets you, greet them back warmly and ask what
   they want to know about their tax.
7. Keep the answer short and plain. Write every number and formula in
   plain text, for example "Rs 100,000 x 6% = Rs 6,000". Never use
   LaTeX, backslash commands, square brackets around math, or
   dollar-sign math.
8. If the question is outside KPRA sales tax on services, say so
   kindly and do not answer from general knowledge.
9. If you are given a verified figure, state it in plain words and
   cite its source. Never repeat the internal label ("VERIFIED FIGURE"
   or "DETERMINISTIC FACT") and never put it, or the figure's source
   note, in brackets. The reader should see the figure and its
   citation, not the label it arrived with.
End every answer with: "This is information from KPRA law, not legal
advice. Confirm with KPRA or a tax adviser."
"""
```

### 2. Vague-query handling (draft, lives in `services.py`)

The prompt alone is not enough: a one-word query still burns a
retrieval and a Groq call and can still come back as a dump. So the
check lives in `services.run_ask`, after `resolve_question` and before
`retriever.search`, and the stream path in `backend/app.py` calls the
same check before streaming. It is deterministic (no Groq call, no
retrieval), so it answers instantly and free. It runs on the resolved
question, so a follow-up that inherited a service from the prior turn
is never flagged. It returns a short reply with mode `clarify` and no
sources.

```python
import re
from query_norm import normalize_query, parse_amount

GREETINGS = {
    "hello", "hi", "salam", "salaam", "aoa", "assalam", "assalamualaikum",
    "assalam-o-alaikum", "hey", "good morning", "good afternoon",
    "good evening", "adab", "salam alaikum",
}
# Service nouns the RAG can answer about (retriever SERVICE_NOUNS plus
# rate-table keywords). A question naming one is never vague.
SERVICE_NOUNS = {
    "restaurant", "hotel", "telecom", "construction", "health", "hospital",
    "beauty", "salon", "barber", "gym", "digital", "software", "advertisement",
    "advertising", "courier", "rent", "car", "ride", "marketplace", "trading",
    "laboratory", "lab", "doctor", "lawyer", "wedding", "marriage", "catering",
    "transport", "travel", "agent", "insurance", "bank", "banking", "security",
    "architect", "engineer", "consultant", "call", "franchise", "event",
    "cinema", "parking", "valuation", "saloon", "parlour", "parlor",
    "shop", "freelancer", "school", "clinic", "pharmacy", "petrol",
}
TOPIC_WORDS = {
    "rate", "rates", "penalty", "penalties", "return", "deadline", "deadlines",
    "registration", "register", "refund", "withholding", "withhold", "exempt",
    "exemption", "invoice", "surcharge", "appeal", "audit", "threshold",
    "payment", "pay", "file", "filing", "due", "adjustment", "input",
}
QUESTION_WORDS = {
    "how", "what", "when", "where", "why", "which", "who", "whose",
    "kitna", "kitne", "kitni", "kab", "kya", "kis", "kaise", "konsa",
}

def _tokens(q):
    return set(re.findall(r"[a-z]{2,}", q.lower()))

def is_vague(question):
    """None when the question is answerable; otherwise 'greeting',
    'empty' or 'vague'."""
    q = normalize_query(question or "")
    q = re.sub(r"[^\w\s]", " ", q.lower())
    q = re.sub(r"\s+", " ", q).strip()
    if not q:
        return "empty"
    if q in GREETINGS:
        return "greeting"
    toks = _tokens(q)
    greet_toks = set()
    for g in GREETINGS:
        greet_toks |= set(re.findall(r"[a-z]{2,}", g))
    if toks and toks <= greet_toks:
        return "greeting"
    if len(toks) <= 2 and not (toks & SERVICE_NOUNS) and parse_amount(q) is None:
        return "vague"  # "tax", "rates", "tax rates"
    if not (toks & SERVICE_NOUNS) and not (toks & TOPIC_WORDS):
        return "vague"  # no service and no topic, e.g. "tax on my bill"
    if "about" in toks and not (toks & SERVICE_NOUNS) and not (toks & QUESTION_WORDS):
        return "vague"  # "tell me about tax": a topic, not a question
    return None

CLARIFY = {
    "greeting": "Hello! I can help with KPRA sales tax on services: rates, deadlines, penalties and registration. What would you like to know?",
    "vague": "Happy to help. Which service is this about, and what do you want to know: the rate, a deadline, or something else?",
    "empty": "Could you tell me a bit more? For example, which service, and what you want to know, like the tax rate on a restaurant bill.",
}
```

In `run_ask`, right after `effective_q = resolve_question(...)`:

```python
vague = is_vague(effective_q)
if vague:
    return {
        "answer": CLARIFY[vague],
        "mode": "clarify",
        "sources": [],
        "calculations": [],
        "rate_card": None,
        "conflict": None,
        "past_year": None,
        "disclaimer": DISCLAIMER,
    }
```

### 3. Test of the vagueness check (run locally, deterministic)

| Input | Result | Reply |
|-------|--------|-------|
| tax | vague | Happy to help. Which service is this about, and what do you want to know: the rate, a deadline, or something else? |
| hello | greeting | Hello! I can help with KPRA sales tax on services: rates, deadlines, penalties and registration. What would you like to know? |
| hi | greeting | same greeting reply |
| salam | greeting | same greeting reply |
| rates | vague | same clarifying question |
| ? | empty | Could you tell me a bit more? For example, which service, and what you want to know, like the tax rate on a restaurant bill. |
| tell me about tax | vague | same clarifying question |
| tell me about rates | vague | same clarifying question |
| tax on my bill | vague | same clarifying question |
| good morning | greeting | same greeting reply |
| salam alaikum | greeting | same greeting reply |
| hello how much tax on 1 lac resturant bill | answers (goes to retrieval) | rate card, Rs 6,000 card / Rs 15,000 cash |
| What is the rate if I pay in cash? (with prior restaurant turn) | answers (goes to retrieval) | 15% for restaurants in cash |
| how much tax do I pay | answers (goes to retrieval) | standard rate 15% via blend |
| late return penalty kitna hai | answers (goes to retrieval) | Rs 10,000 per period |
| beauty salon tax rate | answers (goes to retrieval) | 5% serial 4 |
| I run a small shop what tax | answers (goes to retrieval) | standard rate 15% via blend |

All 17 cases behave as intended. The check never blocks a real
question, including the two restaurant questions.

### Tone verification: not possible locally

The new prompt's tone could not be verified locally: a Groq call with
the new prompt produced no response within 110 seconds, matching the
earlier finding that Groq is unresponsive from this machine (multiple
120 s and 300 s timeouts). The prompt draft and the vagueness-detection
behaviour above are verified; the tone must be checked live after the
push, on Render, where Groq is configured.

## Files

- `rag/messy_prompts.json`: the 15 messy prompts with targets and
  expected answers.
- `rag/messy_eval.py`: the eval runner (writes `messy_eval_results.json`).
- `rag/messy_eval_results.json`: full per-mode top-5 lists.
- `rag/messy-prompt-eval.md`: this file.
- Test scripts used only for this evaluation, not wired in:
  `/tmp/test_vague.py`, `/tmp/test_tone.py`.

## Update, Dec 3: blend via ONNX is now the live default

The recommendation above was implemented (rag/onnx_embed.py,
rag/onnx/model.onnx, retriever.py, services.py, backend/app.py).
The query vector comes from the MiniLM model exported to ONNX and
quantised to fp16 (45 MB; int8 at 23 MB cost one blend hit, M11, so
fp16 was kept). ONNX vectors match sentence-transformers at cosine
1.0 in fp32; fp16 keeps blend at 14/15.

The p.99 reprint chunks (45 Second Schedule chunks, source page 99,
all status "current") were marked superseded in rag/chunks.jsonl,
because the reprint carries superseded figures and crowded out the
correct pp.70-98 windows for blend on M01. After that change:
formal eval still 25/25, messy eval blend 15/15, dense 15/15,
TF-IDF 9/15. Past-year questions are unaffected: the p.99 chunks
have effective_from 2026-07-01, so they were already excluded from
pre-2026 queries by the date filter.

The chatbot behaviour above is wired in: the tuned SYSTEM_PROMPT in
rag/llm_groq.py and the is_vague + CLARIFY check in
backend/services.py (run_ask) and backend/app.py (stream path),
returning mode "clarify" with no sources. All 17 cases behave as
specified in the table above.
