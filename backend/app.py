#!/usr/bin/env python3
"""KPRA RAG FastAPI backend.

Wraps the verified RAG prototype in ../rag/ (retriever + Groq LLM +
deterministic rate table) behind the S7 contract:
  POST /api/v1/ask/stream   SSE: status -> sources -> token -> done/error
  POST /api/v1/ask           REST fallback, same response shape
  POST /api/v1/calculate     deterministic, no LLM
  GET  /api/v1/rates         rate-table rows, filterable
  GET  /api/v1/conversations (+ POST, GET /{id}, PATCH /{id}, DELETE /{id})
  GET  /api/v1/health

Streaming note: the stream uses true Groq token streaming
(llm_groq.answer_stream, via services.stream_llm_answer): tokens are
forwarded to the client as they arrive from Groq, so words appear
while the answer is being generated instead of all at once at the
end. gpt-oss reasons before its first token, so there is still a
pause at the "Drafting the answer..." stage before the first word.
If Groq cannot stream, answer_stream falls back to an extractive
answer yielded word by word, so the SSE flow is identical. The REST
path still uses the non-streaming answer(), with the same
deterministic figures on both paths.
Sources are emitted BEFORE the first token, per the contract.
Follow-up context: both paths resolve the question against the
previous turn in the same conversation (services.resolve_question),
so a follow-up naming only a payment mode ("in cash") inherits the
service named before it ("restaurant").

Run from this directory:
  ./run.sh
  # or: ~/workspace/kpra-rag/.venv/bin/uvicorn app:app --host 127.0.0.1 --port 8000
"""
import asyncio
import json
import os
import sys
import pathlib
from contextlib import asynccontextmanager

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

import services
import store
from schemas import (
    AskRequest, AskResponse, CalculateRequest, CalculateResponse,
    ConversationCreate, ConversationDetail, ConversationOut,
    ConversationRename, HealthOut, SourceOut,
)

# Exact origins only. Dev: Vite on 5173, CRA/Next on 3000. Production
# must replace this list with the real frontend domain; "*" plus
# credentials is rejected by browsers and is never used here.
# Production origins for the deployed frontend (Vercel) are listed here.
# Extra origins can be added with the ALLOWED_ORIGINS env var
# (comma-separated) without a code change.
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
    "https://hisaab-kitaab-iota-nine.vercel.app",
    "https://hisaab-kitaab-ak-dreambig.vercel.app",
    "https://hisaab-kitaab-gu9u50ahe-ak-dreambig.vercel.app",
] + [
    origin.strip()
    for origin in os.environ.get("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load once at startup: TF-IDF matrix + embeddings take a few seconds.
    try:
        from retriever import Retriever
        app.state.retriever = await asyncio.to_thread(Retriever)
        app.state.retriever_error = None
    except Exception as e:  # noqa: BLE001 - startup must not crash the process
        app.state.retriever = None
        app.state.retriever_error = f"{type(e).__name__}: {e}"
    from rate_table import load_table
    app.state.rate_rows = len(load_table())
    yield


app = FastAPI(
    title="KPRA RAG API",
    description="Ask questions about Khyber Pakhtunkhwa sales tax on services, "
                "answered from KPRA law with citations and deterministic "
                "rate calculations. The LLM never computes a number.",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


def _retriever(request: Request):
    r = getattr(request.app.state, "retriever", None)
    if r is None:
        raise HTTPException(
            status_code=503,
            detail=f"Retriever unavailable: {getattr(request.app.state, 'retriever_error', 'not loaded')}")
    return r


def _groq_status():
    try:
        import importlib.util
        if importlib.util.find_spec("dynamic_credentials") is None:
            sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
        import dynamic_credentials  # noqa: F401
        return "configured (custom.groq surrogate)"
    except Exception:  # noqa: BLE001
        import os
        return "env key present" if os.environ.get("GROQ_API_KEY") else "unavailable (extractive fallback)"


@app.get("/", include_in_schema=False)
def root():
    return {"name": "KPRA RAG API", "version": "1.0.0",
            "docs": "/docs", "health": "/api/v1/health"}


@app.get("/api/v1/health", response_model=HealthOut)
def health(request: Request):
    r = getattr(request.app.state, "retriever", None)
    return HealthOut(
        status="ok" if r is not None else "degraded",
        chunks=len(r.chunks) if r is not None else 0,
        rate_rows=getattr(request.app.state, "rate_rows", 0),
        retriever="loaded" if r is not None else f"failed: {getattr(request.app.state, 'retriever_error', '?')}",
        groq=_groq_status(),
    )


def _prior_question(conversation_id):
    """Previous user turn in the same conversation, or None.

    Used only to resolve follow-ups that name a payment mode but no
    service (see services.resolve_question). The store keeps
    user/assistant messages in order, so the last user message is the
    previous turn; a new conversation has none.
    """
    if not conversation_id:
        return None
    conv = store.get_conversation(conversation_id)
    if not conv:
        return None
    for m in reversed(conv.get("messages", [])):
        if m.get("role") == "user":
            return m.get("content")
    return None


@app.post("/api/v1/ask", response_model=AskResponse)
async def ask(req: AskRequest, request: Request):
    retriever = _retriever(request)
    result = await asyncio.to_thread(
        services.run_ask, retriever, req.question, req.k,
        req.include_past, req.mode, req.filters,
        _prior_question(req.conversation_id))
    cid = store.save_turn(req.conversation_id, req.question, result)
    return AskResponse(conversation_id=cid, question=req.question, **result)


def _sse(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


async def _ask_stream_events(req: AskRequest, request: Request):
    retriever = _retriever(request)
    try:
        yield _sse({"type": "status", "stage": "retrieving",
                    "detail": "Searching KPRA law..."})
        # Resolve follow-up context first, so retrieval, the
        # deterministic facts and the LLM all see the same effective
        # question (e.g. "in cash" inherits "restaurant" from the
        # previous turn). The stored history keeps the original.
        effective_q = services.resolve_question(
            req.question, _prior_question(req.conversation_id))
        # Vague or greeting: short clarifying reply, no retrieval and
        # no Groq call. Emitted as a normal done event (mode "clarify",
        # no sources), so the frontend renders it as a regular answer.
        vague = services.is_vague(effective_q)
        if vague:
            result = {
                "answer": services.CLARIFY[vague],
                "mode": "clarify",
                "sources": [],
                "calculations": [],
                "rate_card": None,
                "conflict": None,
                "past_year": None,
                "disclaimer": services.DISCLAIMER,
            }
            cid = store.save_turn(req.conversation_id, req.question, result)
            yield _sse({"type": "done", "conversation_id": cid,
                        "answer": result["answer"], "citations": [],
                        "rate_card": None, "calculations": [],
                        "sources": [], "mode": "clarify",
                        "disclaimer": services.DISCLAIMER, "conflict": None})
            return
        search_q = effective_q
        if req.filters and req.filters.get("service_category"):
            search_q = f"{effective_q} {req.filters['service_category']}"
        # Live default is blend (see services.run_ask); an explicit
        # mode from the request is respected.
        results, info = await asyncio.to_thread(
            retriever.search, search_q, k=req.k,
            include_past=req.include_past, mode=req.mode or "blend")
        if not results:
            result = {
                "answer": ("No relevant chunks were found in the KPRA corpus for "
                           "this question. I cannot answer it from the documents "
                           "provided."),
                "mode": "no-sources",
                "sources": [],
                "calculations": [],
                "rate_card": None,
                "conflict": None,
                "past_year": info.get("past_year"),
                "disclaimer": services.DISCLAIMER,
            }
            cid = store.save_turn(req.conversation_id, req.question, result)
            yield _sse({"type": "done", "conversation_id": cid,
                        "answer": result["answer"], "citations": [],
                        "rate_card": None, "calculations": [],
                        "sources": [], "mode": "no-sources",
                        "disclaimer": services.DISCLAIMER, "conflict": None})
            return
        yield _sse({"type": "status", "stage": "generating",
                    "detail": "Drafting the answer..."})
        facts_text, calculations = await asyncio.to_thread(
            services.build_deterministic_facts, effective_q)
        # Same Second Schedule window injection as services.run_ask,
        # before the sources are emitted, so the source cards support
        # the rate the answer cites.
        row = None
        for calc in calculations:
            if calc.get("kind") == "tax" and calc.get("_row"):
                row = calc["_row"]
                break
        if row is not None:
            sched = retriever.schedule_chunk_for_row(row)
            if sched is not None and all(c["id"] != sched["id"] for c in results):
                cc = dict(sched)
                cc["score"] = results[-1].get("score", 0) if results else 0
                results = results[:req.k - 1] + [cc] if len(results) >= req.k else results + [cc]
        sources = [services.source_out(c, i + 1) for i, c in enumerate(results)]
        yield _sse({"type": "status", "stage": "found_sources",
                    "detail": f"Found {len(sources)} source(s)."})
        yield _sse({"type": "sources", "sources": sources})
        # True token streaming: forward Groq tokens as they arrive,
        # instead of waiting for the whole answer and dumping it.
        answer_parts = []
        mode = None
        async for ev in services.stream_llm_answer(effective_q, results, facts_text):
            if ev.get("type") == "token":
                answer_parts.append(ev.get("text", ""))
                yield _sse({"type": "token", "text": ev.get("text", "")})
            elif ev.get("type") == "complete":
                mode = ev.get("mode")
            elif ev.get("type") == "error":
                if not answer_parts:
                    yield _sse({"type": "error", "code": "llm_failed",
                                "message": str(ev.get("error", "LLM stream failed")),
                                "retryable": True})
                    return
                # Tokens already delivered: end the stream as an error
                # rather than splicing another model's words in.
                yield _sse({"type": "error", "code": "llm_failed",
                            "message": str(ev.get("error", "LLM stream failed")),
                            "retryable": True})
                return
        res = {"answer": "".join(answer_parts),
               "mode": mode or "groq:stream"}
        result = services.assemble_result(
            retriever, results, info, res, calculations)
        cid = store.save_turn(req.conversation_id, req.question, result)
        yield _sse({
            "type": "done",
            "conversation_id": cid,
            "answer": result["answer"],
            "citations": [s["n"] for s in result["sources"]],
            "rate_card": result["rate_card"],
            "calculations": result["calculations"],
            "sources": result["sources"],
            "mode": result["mode"],
            "disclaimer": result["disclaimer"],
            "conflict": result["conflict"],
        })
    except HTTPException:
        raise
    except Exception as e:  # noqa: BLE001 - stream must end with an error event, not a hang
        yield _sse({"type": "error", "code": "llm_failed",
                    "message": f"{type(e).__name__}: {e}", "retryable": True})


@app.post("/api/v1/ask/stream")
async def ask_stream(req: AskRequest, request: Request):
    return StreamingResponse(
        _ask_stream_events(req, request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@app.post("/api/v1/calculate", response_model=CalculateResponse)
def calculate(body: CalculateRequest):
    try:
        return CalculateResponse(**services.calculate(body.kind, body))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


@app.get("/api/v1/rates")
def rates(q: str = Query(None, description="free text: service, keyword or item"),
          item: str = Query(None, description="item prefix, e.g. '2' or '2(ii)'"),
          limit: int = Query(50, ge=1, le=200)):
    rows = services.filter_rates(q=q, item=item, limit=limit)
    return {"count": len(rows), "rows": rows}


@app.get("/api/v1/conversations", response_model=list[ConversationOut])
def list_conversations():
    return [ConversationOut(**c) for c in store.list_conversations()]


@app.post("/api/v1/conversations", response_model=ConversationDetail, status_code=201)
def create_conversation(body: ConversationCreate = None):
    conv = store.create_conversation(body.title if body else None)
    return ConversationDetail(**conv)


@app.get("/api/v1/conversations/{cid}", response_model=ConversationDetail)
def get_conversation(cid: str):
    conv = store.get_conversation(cid)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return ConversationDetail(**conv)


@app.patch("/api/v1/conversations/{cid}", response_model=ConversationDetail)
def rename_conversation(cid: str, body: ConversationRename):
    conv = store.rename_conversation(cid, body.title)
    if conv is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return ConversationDetail(**conv)


@app.delete("/api/v1/conversations/{cid}", status_code=204)
def delete_conversation(cid: str):
    if not store.delete_conversation(cid):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return None
