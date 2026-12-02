# KPRA RAG FastAPI backend

Wraps the verified RAG prototype in `../rag/` (TF-IDF retriever, Groq LLM
via the `custom.groq` surrogate, deterministic rate table) behind the S7
API contract. The LLM never computes a number: every figure comes from
`rate_table.py` and is returned as a structured calculation as well as
being passed to the LLM as a deterministic fact.

## Start

```bash
./run.sh
# http://127.0.0.1:8000  (docs at /docs, OpenAPI at /openapi.json)
```

Uses the existing venv at `~/workspace/kpra-rag/.venv` (fastapi, uvicorn,
sse-starlette installed there). No API key in code, files or env: Groq is
reached only through the surrogate path in `../rag/llm_groq.py`.

## Endpoints

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/api/v1/health` | chunks, rate rows, retriever + Groq status |
| POST | `/api/v1/ask` | REST fallback; same shape as the stream `done` event |
| POST | `/api/v1/ask/stream` | SSE: `status` -> `sources` -> `token` -> `done`/`error`. Sources before the first token. |
| POST | `/api/v1/calculate` | Deterministic, no LLM. Kinds: `tax`, `withholding`, `late_return`, `late_deposit`, `surcharge` |
| GET | `/api/v1/rates?q=&item=&limit=` | Rate-table rows, filterable |
| GET/POST | `/api/v1/conversations` | In-memory history (lost on restart) |
| GET/PATCH/DELETE | `/api/v1/conversations/{id}` | Detail / rename / delete |

CORS: exact origins only (`http://localhost:5173`, `http://localhost:3000`,
and the `127.0.0.1` equivalents). Replace with the production frontend
domain before deploying; never use `*` with credentials.

## Streaming

Groq streaming chunk fields were not verified against Groq docs, so the
stream does **not** use Groq streaming: it runs the same non-streaming
`answer()` as the REST path in a thread and streams that answer in word
chunks. The answer, citations and deterministic figures are therefore
identical on both paths. First token arrives after the Groq round-trip,
but the `status` events (`retrieving`, `found_sources`, `generating`)
give the UI named progress meanwhile.

## Smoke tests

```bash
./test_api.sh
```

## Incident 2026-12-01: server froze on the first /ask (fixed)

Symptom: after the three `/calculate` calls worked, the first `/ask`
(with no `conversation_id`) never returned and afterwards no endpoint
answered at all (health curls timed out, 0 bytes), while the uvicorn
process stayed alive, sleeping, low CPU. Cause was NOT Groq blocking
the event loop: `store.save_turn()` runs on the event loop thread, took
a plain `threading.Lock`, and called `create_conversation()` (which
takes the same lock) from inside its own `with _lock` block. A
non-re-entrant lock acquired twice by the same thread deadlocks
forever, freezing the whole event loop. Even SIGTERM could not stop
the process (graceful shutdown needs the loop); SIGKILL was required.
Fix in `store.py`: `save_turn()` now does the get-or-create BEFORE
taking the lock, and the lock is an `RLock` as defence in depth.
Verified: the exact `save_turn(None, ...)` path hung in isolation
before the fix and returns instantly after; the full test suite passes
after the restart, and health/rates/calculate answer in ~2-4ms while
an `/ask` is in flight.

## Known limits / future work

- In-memory conversations: history is lost on restart. Add a database
  (SQLite is enough) before production.
- No rate limiting yet (S7 suggests slowapi, 30/min/IP on the stream
  endpoint).
- No auth yet (S7 suggests JWT `Authorization: Bearer` when auth is added).
- No true token streaming from Groq (see above); the SSE token events
  chunk a finished answer.
- `filters.service_category` is only honoured as an extra retrieval
  keyword, not as a hard filter.
