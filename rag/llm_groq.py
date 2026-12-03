"""Groq answer module for the KPRA RAG.
Primary path: the registered custom.groq connection. The API key is stored
securely in that connection and is never in this file, in env files, or in
logs. It is swapped in per-request by dynamic_credentials.py, only for
requests to api.groq.com.
  - Primary model: openai/gpt-oss-120b (verified 2026-12-01, HTTP 200)
  - Fallback model: llama-3.3-70b-versatile
  - gpt-oss-120b reasons first, so max_tokens is at least 2048.
  - Temperature 0.2.
  - Groq Cloudflare blocks Python-urllib's default User-Agent (HTTP 403,
    error 1010), so every request sets User-Agent: Mozilla/5.0.
Fallback chain: surrogate (custom.groq) -> GROQ_API_KEY from env (same
headers) -> extractive answer from the retrieved chunks, with citations.
No key anywhere in the code.

Streaming: answer_stream() yields the same answer as token events
({"type": "token", "text": ...}, then {"type": "complete", "mode": ...})
from a Groq stream=True chat completion, so the caller can forward
tokens as they arrive instead of waiting for the whole answer. The
non-streaming answer() is kept for the REST /ask path.

Usage:
    from llm_groq import answer
    result = answer("What is the restaurant rate by card?", chunks)
    # {"mode": "groq:openai/gpt-oss-120b" | "groq:llama-3.3-70b-versatile (fallback)" |
    #  "extractive (no Groq credential)" | "extractive (Groq failed: ...)",
    #  "answer": str, "sources": [reference, ...]}
"""
import json, os, re, sys, urllib.request, urllib.error

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
PRIMARY_MODEL = "openai/gpt-oss-120b"
FALLBACK_MODEL = "llama-3.3-70b-versatile"
TEMPERATURE = 0.2
MAX_TOKENS = 2048
HEADERS = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}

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
   Ask one short question in your own words instead, such as which
   service it is about and whether they want a rate, a deadline or
   something else. Do not say you could not find anything.
6. If someone just greets you (hello, hi, salam, hy, hey), greet them
   back warmly in your own words and ask what they want to know about
   their tax. Do not recite the law and do not say you could not find
   anything. The greeting itself is the whole message, so a warm
   greeting back and one question is the complete answer. The source
   chunks may have nothing to do with a greeting or a vague question;
   in that case follow this rule and rule 5, do not force an answer
   from the chunks.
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

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")

def _chunks_text(chunks):
    out = []
    for i, c in enumerate(chunks, 1):
        out.append(f"[{i}] {c['reference']} (source p. {c['source_page']})\n{c['text'][:2500]}")
    return "\n\n".join(out)

def _request_body(model, question, chunks_text, stream=False):
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content":
             f"Question: {question}\n\nSource chunks (use only these):\n{chunks_text}"},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }
    if stream:
        body["stream"] = True
    return json.dumps(body).encode()

def _post(model, question, chunks_text, use_surrogate, api_key=""):
    body = _request_body(model, question, chunks_text)
    headers = dict(HEADERS)
    if not use_surrogate:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(GROQ_URL, data=body, headers=headers, method="POST")
    if use_surrogate:
        from dynamic_credentials import add_surrogate_to_request, read_json_response
        add_surrogate_to_request(req, "custom.groq", allowed_hosts=["api.groq.com"])
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as r:
            data = read_json_response(r)
    else:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as r:
            data = json.loads(r.read())
    return data["choices"][0]["message"]["content"]

def _post_stream(model, question, chunks_text, use_surrogate, api_key=""):
    """Yield content tokens from a Groq stream=True chat completion.

    Each yield is one content delta (a word or part of one) as it
    arrives from Groq. Raises on HTTP or network errors, so the caller
    can fall through to the next model in the chain. The response is
    read line by line (server-sent events); read_json_response cannot
    be used here because it reads the whole body at once, which would
    defeat the streaming. Timeout is 300s: gpt-oss reasons before its
    first token, and a long answer streams for minutes.
    """
    body = _request_body(model, question, chunks_text, stream=True)
    headers = dict(HEADERS)
    if not use_surrogate:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(GROQ_URL, data=body, headers=headers, method="POST")
    if use_surrogate:
        from dynamic_credentials import add_surrogate_to_request
        add_surrogate_to_request(req, "custom.groq", allowed_hosts=["api.groq.com"])
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=300) as r:
        for raw in r:
            line = raw.decode("utf-8", errors="replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                return
            try:
                data = json.loads(payload)
            except json.JSONDecodeError:
                continue
            delta = data.get("choices", [{}])[0].get("delta", {})
            content = delta.get("content", "")
            if content:
                yield content

def _extractive_answer(question, chunks):
    parts = ["Based on the retrieved KPRA sources (Groq answer unavailable, "
             "so this is an extractive answer from the sources below):\n"]
    for i, c in enumerate(chunks, 1):
        parts.append(f"[{i}] {c['reference']} (p. {c['source_page']}):\n{c['text'][:1200]}")
    parts.append("\nThis is information from KPRA law, not legal advice. "
                 "Confirm with KPRA or a tax adviser.")
    return "\n\n".join(parts)

def answer(question, chunks, model=PRIMARY_MODEL, rate_fact=None):
    """Return {"mode", "answer", "sources"}.

    rate_fact: a deterministic fact string from rate_table.py (verified
    against the Second Schedule PDF). When given, it is passed to the
    model as a fact it must use exactly, not contradict, and cite with
    its source. The model explains; the table decides the rate.
    """
    sources = [c["reference"] for c in chunks]
    text = _chunks_text(chunks)
    if rate_fact:
        text = (f"VERIFIED FIGURE (from the deterministic rate table, checked "
                f"against the Act - state this figure in your answer in plain "
                f"words, use it exactly, do not contradict it, cite its source, "
                f"and do NOT quote this label or put it in brackets):\n{rate_fact}\n\n"
                f"Source chunks (use only these):\n{text}")
    last_err = None
    # 1. Registered custom.groq connection (surrogate, no key in code)
    for mdl, mode in ((PRIMARY_MODEL, f"groq:{PRIMARY_MODEL}"),
                      (FALLBACK_MODEL, f"groq:{FALLBACK_MODEL} (fallback)")):
        try:
            return {"mode": mode, "answer": _post(mdl, question, text, use_surrogate=True),
                    "sources": sources}
        except Exception as e:
            last_err = e
    # 2. GROQ_API_KEY from env, if the surrogate path is unavailable
    key = os.environ.get("GROQ_API_KEY", "")
    if key:
        for mdl, mode in ((PRIMARY_MODEL, f"groq-env:{PRIMARY_MODEL}"),
                          (FALLBACK_MODEL, f"groq-env:{FALLBACK_MODEL} (fallback)")):
            try:
                return {"mode": mode, "answer": _post(mdl, question, text, use_surrogate=False, api_key=key),
                        "sources": sources}
            except Exception as e:
                last_err = e
    return {"mode": f"extractive (Groq failed: {type(last_err).__name__}: {last_err})" if last_err
            else "extractive (no Groq credential)",
            "answer": _extractive_answer(question, chunks), "sources": sources}

def answer_stream(question, chunks, model=PRIMARY_MODEL, rate_fact=None):
    """Yield dict events for a streamed answer.

    Yields {"type": "token", "text": ...} per content token as it
    arrives from Groq, then exactly one {"type": "complete", "mode": ...}
    with the mode that produced the answer. The mode is only confirmed
    once the first token arrives, so a model that fails before its
    first token falls through to the next model in the chain. A model
    that fails after tokens started yields {"type": "error", "error": ...}
    instead, because the answer is already half delivered and another
    model's words must not be spliced in. If no Groq model can stream,
    the extractive answer is yielded word by word (whitespace kept)
    followed by a complete event, so the SSE flow is identical even
    when Groq is unavailable.
    """
    sources = [c["reference"] for c in chunks]
    text = _chunks_text(chunks)
    if rate_fact:
        text = (f"VERIFIED FIGURE (from the deterministic rate table, checked "
                f"against the Act - state this figure in your answer in plain "
                f"words, use it exactly, do not contradict it, cite its source, "
                f"and do NOT quote this label or put it in brackets):\n{rate_fact}\n\n"
                f"Source chunks (use only these):\n{text}")
    last_err = None
    # Same fallback chain as answer(): surrogate primary + fallback,
    # then GROQ_API_KEY from env primary + fallback, then extractive.
    attempts = []
    for mdl, mode in ((PRIMARY_MODEL, f"groq:{PRIMARY_MODEL}"),
                      (FALLBACK_MODEL, f"groq:{FALLBACK_MODEL} (fallback)")):
        attempts.append((mdl, mode, True))
    key = os.environ.get("GROQ_API_KEY", "")
    if key:
        for mdl, mode in ((PRIMARY_MODEL, f"groq-env:{PRIMARY_MODEL}"),
                          (FALLBACK_MODEL, f"groq-env:{FALLBACK_MODEL} (fallback)")):
            attempts.append((mdl, mode, False))
    for mdl, mode, use_surrogate in attempts:
        n_tokens = 0
        try:
            for tok in _post_stream(mdl, question, text,
                                    use_surrogate=use_surrogate,
                                    api_key=key if not use_surrogate else ""):
                n_tokens += 1
                yield {"type": "token", "text": tok}
        except Exception as e:
            last_err = e
            if n_tokens:
                yield {"type": "error",
                       "error": f"{type(e).__name__}: {e}"}
                return
            continue
        if n_tokens == 0:
            last_err = RuntimeError("empty stream")
            continue
        yield {"type": "complete", "mode": mode, "sources": sources}
        return
    mode = (f"extractive (Groq failed: {type(last_err).__name__}: {last_err})" if last_err
            else "extractive (no Groq credential)")
    for part in re.split(r"(\s+)", _extractive_answer(question, chunks)):
        if part:
            yield {"type": "token", "text": part}
    yield {"type": "complete", "mode": mode, "sources": sources}
