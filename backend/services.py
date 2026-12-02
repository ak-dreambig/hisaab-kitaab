"""RAG orchestration for the FastAPI backend.

This mirrors the CLI in ../rag/ask.py exactly (same triggers, same
regexes, same deterministic-fact rule), but returns structured data
instead of printing. The RAG modules themselves are NOT modified and
NOT re-implemented here:
- retrieval: ../rag/retriever.py (Retriever, format_sources, DISCLAIMER)
- LLM: ../rag/llm_groq.py (answer; Groq via the custom.groq surrogate,
  never a key in code/files/env)
- numbers: ../rag/rate_table.py (lookup, compute_tax, find_amount,
  late_return_penalty, late_deposit_penalty, default_surcharge,
  withholding_rate, format_row)

The rule that matters most (rag/README.md): every computed figure is
BOTH passed to the LLM as a deterministic fact AND returned as a
structured calculation, so the prose can never contradict the number.
A Groq run once answered Rs 9,000 for a late return while the correct
s.53 serial 4 figure is Rs 10,000; the deterministic block is the
authority, not the prose.
"""
import asyncio
import queue
import re
import sys
import pathlib
import threading

RAG_DIR = pathlib.Path(__file__).resolve().parent.parent / "rag"
sys.path.insert(0, str(RAG_DIR))

from retriever import Retriever, DISCLAIMER  # noqa: E402
from llm_groq import answer as llm_answer  # noqa: E402
from rate_table import (  # noqa: E402
    lookup, compute_tax, find_amount, format_row,
    late_return_penalty, late_deposit_penalty,
    default_surcharge, withholding_rate, load_table,
    restaurant_payment_split, prior_service_context, PAYMENT_WORDS,
)
from query_norm import normalize_query, parse_amount  # noqa: E402
from ask import RATE_WORDS, PENALTY_WORDS  # noqa: E402 - triggers only, logic stays in ask.py

# Sources for the coded penalty / surcharge rules (see rate_table.py).
S53_SERIAL4_REF = ("KP Sales Tax on Services Act 2022, s.53 serial 4, "
                   "as substituted by Finance Act 2026, in force 2026-07-01")
S53_SERIAL10_REF = ("KP Sales Tax on Services Act 2022, s.53 serial 10, "
                    "as substituted by Finance Act 2026, in force 2026-07-01")
S54_REF = ("KP Sales Tax on Services Act 2022, s.54, "
           "in force 2026-07-01")
WITHHOLDING_REF = ("KP STS Special Procedure (Withholding) Regulation 2024 "
                   "(KPRA Regulation No. I of 2024), notified 8 Nov 2024, "
                   "gazetted 3 Jan 2025, as amended 16 Jun 2025")


def source_out(chunk, n):
    """One retrieved chunk as a source card for the UI (S7 shape)."""
    return {
        "id": chunk.get("id", f"chunk-{n}"),
        "n": n,
        "title": chunk.get("title", ""),
        "document": chunk.get("document", ""),
        "section": chunk.get("section_or_schedule_item", ""),
        "page": chunk.get("source_page", 0),
        "excerpt": (chunk.get("text", "") or "")[:300],
        "reference": chunk.get("reference", ""),
        "score": chunk.get("score", 0.0),
    }


def _rate_card_from_row(row, amount):
    """Structured RateResultCard payload for a matched rate-table row."""
    if row.get("rate_basis") == "fixed_pkr_per_function":
        rate_txt = f"Rs {row['rate_fixed_pkr']:,.0f} per function"
        rate_pct = None
    else:
        rate_txt = f"{row['rate_percent']}%"
        rate_pct = row["rate_percent"]
    if amount:
        tax, note = compute_tax(amount, row)
        formula = f"Rs {amount:,.0f} x {note} = Rs {tax:,.2f}"
        headline = f"Rs {tax:,.2f}"
        headline_pkr = tax
    else:
        formula = rate_txt
        headline = rate_txt
        headline_pkr = None
    return {
        "kind": "tax",
        "label": "Calculated, not AI-generated",
        "headline": headline,
        "headline_pkr": headline_pkr,
        "formula": formula,
        "inputs": {"amount_pkr": amount, "service": row["service"],
                   "item": row["item"]},
        "citation": f"{row['source']}, effective {row['effective_from']}, "
                    f"PDF p.{row['source_page']}",
        "law_as_of": row["effective_from"],
        "input_tax_adjustable": row["input_tax_adjustable"],
        "ambiguous": None,
        "_rate_pct": rate_pct,
        "_rate_basis": row.get("rate_basis"),
        "_row": row,
    }


def build_deterministic_facts(question):
    """Mirror of ask.py main(): rate lookup + penalty/surcharge parsing.

    Returns (facts_text or None, calculations list). facts_text is the
    string passed to the LLM as rate_fact; calculations are the
    structured blocks returned to the UI. Both carry the same figures.
    """
    qlow = (question or "").lower()
    facts = []
    calculations = []

    if any(w in qlow for w in RATE_WORDS):
        matches = lookup(question)
        if matches and matches[0][1] >= 3:
            row = matches[0][0]
            split = restaurant_payment_split(question, matches)
            if split is not None:
                # Restaurant bill, no payment mode named: the rate depends
                # on how the bill is paid, so compute both outcomes
                # deterministically (6% by card, 15% standard rate in
                # cash) instead of guessing one. The card row is the
                # primary card; the cash outcome rides in "ambiguous",
                # the same slot the close-second-match path uses.
                digital_row, cash_row = split
                amount = find_amount(question)
                rate_fact = (
                    format_row(digital_row)
                    + "\nThe rate depends on how the bill is paid: 6% when "
                    "paid digitally (card, wallet, QR, online banking), and "
                    "the standard rate of 15% when paid in cash "
                    "(Clarification I to serial 2).\n"
                    + format_row(cash_row))
                card = _rate_card_from_row(digital_row, amount)
                cash_card = _rate_card_from_row(cash_row, amount)
                cash_card.pop("_rate_pct", None)
                cash_card.pop("_rate_basis", None)
                cash_card.pop("_row", None)
                card["ambiguous"] = cash_card
                facts.append(rate_fact)
                if amount:
                    tax, note = compute_tax(amount, digital_row)
                    card["formula"] = (f"Rs {amount:,.0f} x {note} = Rs {tax:,.2f}")
                calculations.append(card)
            else:
                rate_fact = format_row(row)
                card = _rate_card_from_row(row, find_amount(question))
                if len(matches) > 1 and matches[1][1] >= matches[0][1] - 1.0:
                    rate_fact += ("\nAMBIGUOUS: a second table row also matches closely, "
                                  "present both and explain the difference:\n"
                                  + format_row(matches[1][0]))
                    card["ambiguous"] = _rate_card_from_row(
                        matches[1][0], find_amount(question))
                    card["ambiguous"].pop("_rate_pct", None)
                    card["ambiguous"].pop("_rate_basis", None)
                    card["ambiguous"].pop("_row", None)
                facts.append(rate_fact)
                amount = find_amount(question)
                if amount:
                    tax, note = compute_tax(amount, row)
                    card["formula"] = (f"Rs {amount:,.0f} x {note} = Rs {tax:,.2f}")
                calculations.append(card)

    if any(w in qlow for w in PENALTY_WORDS):
        m_days = re.search(r"(\d+)\s*days?\s*(late|after|past)", qlow)
        if m_days and "return" in qlow:
            pen, why = late_return_penalty(int(m_days.group(1)))
            facts.append(f"Verified figure (s.53 serial 4, KP Sales Tax "
                         f"on Services Act 2022, use this figure exactly): late return "
                         f"penalty is Rs {pen:,.0f}. {why}.")
            calculations.append({
                "kind": "late_return_penalty",
                "label": "Calculated, not AI-generated",
                "headline": f"Rs {pen:,.0f}",
                "headline_pkr": float(pen),
                "formula": f"Rs {pen:,.0f}. {why}",
                "inputs": {"days_late": int(m_days.group(1))},
                "citation": S53_SERIAL4_REF,
                "law_as_of": "2026-07-01",
                "input_tax_adjustable": None,
                "ambiguous": None,
            })
        m_amt = re.search(r"(?:tax (?:due|payable)|rs\.?\s*([\d,]+))", qlow)
        if "surcharge" in qlow and m_amt:
            try:
                amt = float((m_amt.group(1) or "0").replace(",", ""))
            except ValueError:
                amt = 0
            if amt:
                months = re.search(r"(\d+)\s*months?", qlow)
                sur, why = default_surcharge(amt, int(months.group(1)) if months else 1,
                                             fraud="fraud" in qlow)
                facts.append(f"Verified figure (s.54, KP Sales Tax on "
                             f"Services Act 2022, use this figure exactly): default "
                             f"surcharge is Rs {sur:,.2f}. {why}.")
                calculations.append({
                    "kind": "surcharge",
                    "label": "Calculated, not AI-generated",
                    "headline": f"Rs {sur:,.2f}",
                    "headline_pkr": sur,
                    "formula": f"Rs {sur:,.2f}. {why}",
                    "inputs": {"tax_due": amt,
                               "months_late": int(months.group(1)) if months else 1,
                               "fraud": "fraud" in qlow},
                    "citation": S54_REF,
                    "law_as_of": "2026-07-01",
                    "input_tax_adjustable": None,
                    "ambiguous": None,
                })

    facts_text = "\n".join(facts) if facts else None
    return facts_text, calculations


def public_calculation(calc):
    """Strip the private _row/_rate_* keys before serialising."""
    return {k: v for k, v in calc.items() if not k.startswith("_")}


# The model sometimes echoes the internal fact label into its prose, e.g.
# "Rs 10,000 per tax period 【DETERMINISTIC FACT (computed from s.53 ...)】".
# That label is an internal instruction, never part of an answer: strip any
# bracketed or bare occurrence of it (both the old DETERMINISTIC FACT label
# and the newer VERIFIED FIGURE label) before the answer leaves the backend.
# This also cleans answers stored before the prompt fix. The figure and its
# citation are untouched - only the label is removed.
_FACT_MARKER_RE = re.compile(
    r"【[^】]*?(?:DETERMINISTIC FACT|VERIFIED FIGURE)[^】]*?】"
    r"|\[[^\]]*?(?:DETERMINISTIC FACT|VERIFIED FIGURE)[^\]]*?\]"
    r"|(?:DETERMINISTIC FACT|VERIFIED FIGURE)\s*\([^)]*\)",
    re.IGNORECASE,
)


def strip_fact_markers(answer: str) -> str:
    if not answer:
        return answer
    cleaned = _FACT_MARKER_RE.sub("", answer)
    return re.sub(r"[ \t]{2,}", " ", cleaned).strip()


def assemble_result(retriever, results, info, llm_res, calculations):
    """Combine retrieved sources + LLM answer + deterministic calculations
    into the AskResponse payload (minus conversation_id). Shared by the
    REST path and the SSE stream so both return identical shapes."""
    sources = [source_out(c, i + 1) for i, c in enumerate(results)]
    rate_card = None
    for c in calculations:
        if c["kind"] == "tax":
            rate_card = public_calculation(c)
            break
    return {
        "answer": strip_fact_markers(llm_res["answer"]),
        "mode": llm_res["mode"],
        "sources": sources,
        "calculations": [public_calculation(c) for c in calculations],
        "rate_card": rate_card,
        "conflict": retriever.rate_conflict(results) or None,
        "past_year": info.get("past_year"),
        "disclaimer": DISCLAIMER,
    }


def resolve_question(question, prior_question=None):
    """Effective question for retrieval, lookup and the LLM.

    Follow-up context: when the current question names a payment mode
    ("in cash", "by card") but no service, and the previous turn named
    one, inherit that service (e.g. "restaurant"), so the deterministic
    lookup and the retrieval both see it. Otherwise the question is
    returned unchanged. The original question is what gets stored in
    the conversation history; this is only the resolved form used to
    answer it.
    """
    q = question or ""
    if not prior_question:
        return q
    qlow = q.lower()
    if not any(w in qlow for w in PAYMENT_WORDS):
        return q
    cur = lookup(q)
    if cur and cur[0][1] >= 3:
        return q
    ctx = prior_service_context(prior_question)
    if not ctx:
        return q
    return f"{q} {ctx}"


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
    'empty' or 'vague'. Deterministic, no Groq call and no retrieval,
    so a one-word question gets a short clarifying reply instead of a
    dump of source excerpts. Runs on the resolved question, so a
    follow-up that inherited a service from the prior turn is never
    flagged."""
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


async def stream_llm_answer(question, results, facts_text):
    """Async generator forwarding Groq tokens as they arrive.

    answer_stream() in llm_groq does blocking network reads, so it
    runs in a worker thread and pushes its events into a queue; this
    generator drains the queue without blocking the event loop. It
    yields the same dict events answer_stream yields: {"type":
    "token", "text": ...} per token, then {"type": "complete",
    "mode": ...} once, or {"type": "error", "error": ...} if the
    stream fails after tokens started. The caller assembles the full
    text from the token events.
    """
    from llm_groq import answer_stream

    q = queue.Queue()

    def _worker():
        try:
            for ev in answer_stream(question, results, rate_fact=facts_text):
                q.put(ev)
        except Exception as e:  # noqa: BLE001 - worker must not die silently
            q.put({"type": "error", "error": f"{type(e).__name__}: {e}"})
        finally:
            q.put(None)

    threading.Thread(target=_worker, daemon=True).start()
    loop = asyncio.get_running_loop()
    while True:
        ev = await loop.run_in_executor(None, q.get)
        if ev is None:
            return
        yield ev


def run_ask(retriever, question, k=5, include_past=None, mode=None, filters=None, prior_question=None):
    """Full RAG turn: retrieve -> deterministic facts -> LLM -> result dict.

    Blocking (Groq + retrieval); the app runs it in a thread. Returns a
    dict matching AskResponse, minus conversation_id. prior_question is
    the previous user turn in the same conversation, used only to
    resolve follow-ups that name a payment mode but no service (see
    resolve_question); the stored history keeps the original question.
    Live default retrieval is blend (TF-IDF + ONNX dense, 50/50): on
    messy real-user prompts blend scores 15/15 against TF-IDF 9/15.
    A vague question or a greeting returns a short clarifying reply
    (mode "clarify", no sources) without retrieval or a Groq call.
    """
    effective_q = resolve_question(question, prior_question)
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
    if mode is None:
        mode = "blend"
    search_q = effective_q
    if filters and filters.get("service_category"):
        search_q = f"{effective_q} {filters['service_category']}"
    results, info = retriever.search(search_q, k=k, include_past=include_past,
                                     mode=mode)
    if not results:
        return {
            "answer": ("No relevant chunks were found in the KPRA corpus for "
                       "this question. I cannot answer it from the documents "
                       "provided."),
            "mode": "no-sources",
            "sources": [],
            "calculations": [],
            "rate_card": None,
            "conflict": None,
            "past_year": info.get("past_year"),
            "disclaimer": DISCLAIMER,
        }
    facts_text, calculations = build_deterministic_facts(effective_q)
    # If a rate row drove the answer, make sure the Second Schedule window
    # it cites is among the sources, or the source cards will not support
    # the answer (TF-IDF alone does not surface schedule windows for
    # short service-name questions like "IT services"). The schedule
    # window replaces the lowest-scoring retrieved chunk, keeping five.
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
            results = results[:k - 1] + [cc] if len(results) >= k else results + [cc]
    res = llm_answer(effective_q, results, rate_fact=facts_text)
    return assemble_result(retriever, results, info, res, calculations)


def calculate(kind, body):
    """Deterministic calculation, no LLM. Raises ValueError on bad input.

    Mirrors rate_table.py exactly; every figure here is also what
    build_deterministic_facts() produces for the same inputs.
    """
    kind = (kind or "tax").lower()
    if kind == "tax":
        q = body.question or body.service or ""
        if body.amount_pkr is not None:
            amount = body.amount_pkr
        else:
            amount = find_amount(q)
        lookup_q = q
        if body.payment_mode:
            lookup_q = f"{q} paid by {body.payment_mode}"
        matches = lookup(lookup_q, payment_mode=body.payment_mode,
                         corporate=body.corporate)
        if not matches or matches[0][1] < 3:
            raise ValueError(
                "No rate-table row matches that service closely enough to "
                "calculate from. Ask the RAG a question instead, or name the "
                "service more precisely (e.g. restaurant, telecom, construction).")
        row = matches[0][0]
        card = _rate_card_from_row(row, amount)
        if len(matches) > 1 and matches[1][1] >= matches[0][1] - 1.0:
            card["ambiguous"] = _rate_card_from_row(matches[1][0], amount)
            card["ambiguous"].pop("_rate_pct", None)
            card["ambiguous"].pop("_rate_basis", None)
            card["ambiguous"].pop("_row", None)
        tax = None
        total = None
        if amount:
            tax, _note = compute_tax(amount, row)
            total = round(amount + tax, 2) if row.get("rate_basis") == "percent" else None
        return {
            "kind": "tax",
            "label": "Calculated, not AI-generated",
            "headline": card["headline"],
            "headline_pkr": card["headline_pkr"],
            "formula": card["formula"],
            "inputs": {"amount_pkr": amount, "service": row["service"],
                       "item": row["item"],
                       "payment_mode": body.payment_mode,
                       "corporate": body.corporate},
            "citation": card["citation"],
            "law_as_of": card["law_as_of"],
            "rate_pct": card["_rate_pct"],
            "rate_basis": card["_rate_basis"],
            "tax_pkr": tax,
            "total_pkr": total,
            "input_tax_adjustable": row["input_tax_adjustable"],
            "row": row,
            "ambiguous": card["ambiguous"],
        }
    if kind == "withholding":
        pct, para, why = withholding_rate(
            service_kind=body.service_kind or body.service or body.question or "",
            supplier_status=body.supplier_status or "",
            recipient=body.recipient or "")
        amount = body.amount_pkr
        withheld = None
        if amount:
            withheld = round(amount * pct / 100.0, 2)
        return {
            "kind": "withholding",
            "label": "Calculated, not AI-generated",
            "headline": f"{pct}% withholding ({para})" + (f" = Rs {withheld:,.2f} on Rs {amount:,.0f}" if withheld is not None else ""),
            "headline_pkr": withheld,
            "formula": (f"{pct}% of Rs {amount:,.0f} = Rs {withheld:,.2f}" if withheld is not None else f"{pct}% of the tax"),
            "inputs": {"amount_pkr": amount,
                       "service_kind": body.service_kind or body.service,
                       "supplier_status": body.supplier_status,
                       "recipient": body.recipient},
            "citation": f"{WITHHOLDING_REF}, {para}",
            "law_as_of": "2024-11-08",
            "rate_pct": float(pct),
            "rate_basis": "percent",
            "tax_pkr": withheld,
            "total_pkr": None,
            "input_tax_adjustable": None,
            "row": None,
            "ambiguous": None,
        }
    if kind == "late_return":
        if body.days_late is None:
            days = None
            m = re.search(r"(\d+)\s*days?", (body.question or ""), re.I)
            if m:
                days = int(m.group(1))
            if days is None:
                raise ValueError("late_return needs days_late, or a question naming the number of days late.")
        else:
            days = body.days_late
        pen, why = late_return_penalty(days)
        return {
            "kind": "late_return",
            "label": "Calculated, not AI-generated",
            "headline": f"Rs {pen:,.0f}",
            "headline_pkr": float(pen),
            "formula": f"Rs {pen:,.0f}. {why}",
            "inputs": {"days_late": days},
            "citation": S53_SERIAL4_REF,
            "law_as_of": "2026-07-01",
            "rate_pct": None,
            "rate_basis": None,
            "tax_pkr": float(pen),
            "total_pkr": None,
            "input_tax_adjustable": None,
            "row": None,
            "ambiguous": None,
        }
    if kind == "late_deposit":
        tax = body.tax_payable
        if tax is None:
            amt = find_amount(body.question or "")
            if amt is None:
                raise ValueError("late_deposit needs tax_payable, or a question naming the tax amount.")
            tax = amt
        pen, why = late_deposit_penalty(tax, first_miscalculation=body.first_miscalculation)
        return {
            "kind": "late_deposit",
            "label": "Calculated, not AI-generated",
            "headline": f"Rs {pen:,.2f}",
            "headline_pkr": float(pen),
            "formula": f"Rs {pen:,.2f}. {why}",
            "inputs": {"tax_payable": tax,
                       "first_miscalculation": body.first_miscalculation},
            "citation": S53_SERIAL10_REF,
            "law_as_of": "2026-07-01",
            "rate_pct": None,
            "rate_basis": None,
            "tax_pkr": float(pen),
            "total_pkr": None,
            "input_tax_adjustable": None,
            "row": None,
            "ambiguous": None,
        }
    if kind == "surcharge":
        tax = body.tax_due if body.tax_due is not None else body.tax_payable
        months = body.months_late
        if tax is None:
            amt = find_amount(body.question or "")
            if amt is None:
                raise ValueError("surcharge needs tax_due, or a question naming the tax amount.")
            tax = amt
        if months is None:
            m = re.search(r"(\d+)\s*months?", (body.question or ""), re.I)
            months = float(m.group(1)) if m else 1
        sur, why = default_surcharge(tax, months, fraud=body.fraud)
        rate = 36 if body.fraud else 24
        return {
            "kind": "surcharge",
            "label": "Calculated, not AI-generated",
            "headline": f"Rs {sur:,.2f}",
            "headline_pkr": sur,
            "formula": (f"Rs {tax:,.0f} x {rate}% x {months} month(s) / 12 = "
                        f"Rs {sur:,.2f}. {why}"),
            "inputs": {"tax_due": tax, "months_late": months, "fraud": body.fraud},
            "citation": S54_REF,
            "law_as_of": "2026-07-01",
            "rate_pct": float(rate),
            "rate_basis": "percent_per_annum",
            "tax_pkr": sur,
            "total_pkr": None,
            "input_tax_adjustable": None,
            "row": None,
            "ambiguous": None,
        }
    raise ValueError(f"Unknown kind '{kind}'. Use tax, withholding, late_return, late_deposit or surcharge.")


def filter_rates(q=None, item=None, limit=50):
    """Rate-table rows for GET /api/v1/rates, filterable by free text."""
    rows = load_table()
    out = []
    ql = (q or "").lower()
    for r in rows:
        if item and not r["item"].startswith(item):
            continue
        if ql:
            hay = (r["service"] + " " + " ".join(r.get("keywords", []))
                   + " " + r["item"] + " " + r.get("condition", "")).lower()
            if ql not in hay:
                continue
        out.append(r)
        if len(out) >= limit:
            break
    return out
