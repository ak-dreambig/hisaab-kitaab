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

Usage:
    from llm_groq import answer
    result = answer("What is the restaurant rate by card?", chunks)
    # {"mode": "groq:openai/gpt-oss-120b" | "groq:llama-3.3-70b-versatile (fallback)" |
    #  "extractive (no Groq credential)" | "extractive (Groq failed: ...)",
    #  "answer": str, "sources": [reference, ...]}
"""
import json, os, sys, urllib.request, urllib.error

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
PRIMARY_MODEL = "openai/gpt-oss-120b"
FALLBACK_MODEL = "llama-3.3-70b-versatile"
TEMPERATURE = 0.2
MAX_TOKENS = 2048
HEADERS = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}

SYSTEM_PROMPT = """You answer questions about Khyber Pakhtunkhwa sales tax on services (KPRA)
using ONLY the source chunks given to you. Rules, no exceptions:
1. Every factual claim must cite the chunk it came from, using its reference
   string exactly (document, section or schedule item, amending instrument,
   effective date). If no chunk supports a claim, do not make it.
2. Never invent a rate, threshold, amount, date, section number or deadline.
   If the chunks do not contain the rate or date asked for, say so plainly.
3. If the chunks disagree on a rate, say they disagree, quote both, and do
   not pick one silently. Note the effective dates that explain the difference.
4. Rates have conditions (corporate vs non-corporate, card vs cash, approval
   date, place of supply). State the condition with the rate, never the rate alone.
5. Keep the answer short and plain. End with: "This is information from KPRA
   law, not legal advice. Confirm with KPRA or a tax adviser."
6. Write every number and formula in plain text, for example
   "Rs 100,000 x 6% = Rs 6,000". Never use LaTeX, backslash commands,
   square brackets around math, or dollar-sign math.
7. If the question is outside KPRA sales tax on services, say so and do not
   answer from general knowledge.
8. If you are given a verified figure, state it in plain words and cite its
   source. Never repeat the internal label ("VERIFIED FIGURE" or
   "DETERMINISTIC FACT") and never put it, or the figure's source note, in
   brackets — the reader should see the figure and its citation, not the
   label it arrived with.
"""

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")

def _chunks_text(chunks):
    out = []
    for i, c in enumerate(chunks, 1):
        out.append(f"[{i}] {c['reference']} (source p. {c['source_page']})\n{c['text'][:2500]}")
    return "\n\n".join(out)

def _post(model, question, chunks_text, use_surrogate, api_key=""):
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content":
             f"Question: {question}\n\nSource chunks (use only these):\n{chunks_text}"},
        ],
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }).encode()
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
