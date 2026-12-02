#!/usr/bin/env python3
"""Deterministic KPRA rate calculator.

All rates come from rate_table.json, which was extracted word-for-word
from the Second Schedule of the KP Sales Tax on Services Act 2022
(consolidated, updated to Finance Act 2026) and verified against the PDF
in rate_table_verify.md. The LLM never computes a rate or a tax amount
from memory: ask.py calls lookup() first and shows the table row, then
the LLM explains it. Penalties (s.53) and default surcharge (s.54) are
also coded here from the Act text, not from memory.

Rules coded here, with their sources:
- Standard rate 15% (s.9): every taxable service not in the Second
  Schedule at a different rate.
- Restaurant/hotel, digital payment (card, wallet, QR, online banking):
  6%, no input tax adjustment or refund (Second Schedule Part II
  serial 2(ii)/(iii) proviso, as substituted 13 May 2026). Cash payment:
  standard rate 15% (Clarification I, same serial). Dhaba / hut-type
  non-air-conditioned roadside restaurants: 2% (serial 2(iv)).
- Withholding (Withholding Regulation 2024, KPRA Reg. No. I of 2024):
  para 5 full withholding (100% of the tax) for advertisement services,
  unregistered or inactive suppliers, services to Federal/Provincial
  Government departments or public sector institutions, services by
  out-of-province persons not registered with KPRA, and services taxed
  at a reduced rate; para 6 fifty percent (50%) in all other cases;
  para 4 no withholding on telecom, banking and courier services
  (excluding services between telecom/banking/courier companies
  themselves).
- Late return penalty (s.53 serial 4): Rs 10,000 per tax period (or
  fraction), or Rs 300 per day if the return is filed within 10 days
  of the due date.
- Late deposit penalty (s.53 serial 10): Rs 50,000 or 5% of the tax
  payable for the period, whichever is higher; no penalty if it is a
  first miscalculation in the financial year.
- Default surcharge (s.54): 24% per annum, 36% per annum for tax
  fraud; period reckoned from the 16th day of the month following the
  due date; a period of less than a month counts as a full month.
"""
import json, math, pathlib, re

from query_norm import normalize_query, parse_amount

BASE = pathlib.Path(__file__).parent
TABLE = BASE / "rate_table.json"

_table = None

def load_table():
    global _table
    if _table is None:
        data = json.loads((TABLE).read_text(encoding="utf-8"))
        _table = data["rows"]
    return _table

def standard_row():
    for r in load_table():
        if r["item"] == "s.9":
            return r
    return None

GENERIC = {"rate", "rates", "tax", "taxes", "services", "service", "standard",
           "general", "what", "kpra", "sales", "pay", "paid", "bill", "much",
           "how", "the", "for", "on", "is", "are", "of", "a", "an", "in", "to",
           "per", "and", "with", "from", "this", "that", "does", "do"}

def _tokens(text):
    toks = set(re.findall(r"[a-z]{3,}", (text or "").lower()))
    # "IT" is two letters but a real service keyword (digital/IT services).
    # The phrase "IT services" (or "IT-based") is unambiguous: it names the
    # service category, never the pronoun, so it counts even without a
    # companion word like "digital". A bare "it" ("is it taxable?") does
    # not count, or a vague question would hijack the IT row.
    t = (text or "").lower()
    if re.search(r"\bit\b", t) and (
        any(w in t for w in ("digital", "software", "tech", "computer"))
        or "it service" in t
        or "it-based" in t
        or "it based" in t
    ):
        toks.add("it")
    return toks - GENERIC

def lookup(query, payment_mode=None, corporate=None):
    """Best matching rate row(s) for a question.

    Returns a list of (row, score, why) sorted best first. Keyword
    overlap on the row's keywords and service text drives the match;
    generic words (rate, tax, services) are ignored for scoring, or
    the standard-rate row would win every question. Payment mode
    (card/cash/digital) and corporate status steer the restaurant/
    hotel rows, which is where the rate depends on them. Never invents
    a row: if nothing matches, the list is empty and the caller must
    fall back to retrieval, not to a guessed rate.

    The question is normalised first (query_norm.normalize_query), so
    a misspelt service name ("resturant") and a South Asian amount
    ("1 lac") match the same rows as the formal wording.
    """
    q = normalize_query(query)
    qtokens = _tokens(q)
    if payment_mode:
        qtokens |= _tokens(normalize_query(payment_mode))
    scored = []
    for r in load_table():
        kw = set(r.get("keywords", [])) - GENERIC
        service_tokens = _tokens(r["service"])
        overlap = len(qtokens & kw)
        service_overlap = len(qtokens & service_tokens)
        score = 3.0 * overlap + 0.5 * service_overlap
        base = score
        # a question asking for a "rate" is usually about a percent
        # rate, not a fixed per-case/per-function charge
        if ("rate" in q or "percent" in q) and r.get("rate_basis") == "percent":
            score += 0.5
        # "standard rate" asked outright: the s.9 row is the answer
        if "standard rate" in q and r["item"] == "s.9":
            score += 8
        # restaurant / hotel paid in cash: Clarification I says the
        # applicable rate is the standard rate of tax (s.9, 15%).
        if ("cash" in q and any(w in q for w in ("restaurant", "hotel", "club"))
                and r["item"] == "s.9"):
            score += 8
        # wedding hall capacity picks the fixed-tax category
        if r["item"].startswith("2(v) Cat"):
            mcap = re.search(r"(\d{2,4})\s*(?:guests|persons|people|capacity)", q)
            if mcap:
                cap = int(mcap.group(1))
                cat = r["item"][-1]
                if (cat == "A" and cap >= 500) or (cat == "B" and 300 < cap < 500) or (cat == "C" and cap <= 300):
                    score += 8
        # restaurant / hotel: the rate depends on how the bill was paid.
        # These boosts only apply when the row already matched a
        # restaurant/hotel keyword (base > 0); otherwise an unrelated
        # question mentioning "online" or "card" would hijack the row.
        # "online" counts as digital payment only with payment context,
        # so "online trading platforms" does not trigger the 6% row.
        if base > 0 and r["item"] in ("2(ii)", "2(ii)/(iii)", "2(iv)"):
            payment_ctx = any(w in q for w in ("pay", "payment", "bill", "received"))
            digital = any(w in q for w in ("card", "wallet", "qr", "debit", "credit", "prepaid")) \
                or ("online" in q and payment_ctx)
            cash = "cash" in q
            if r["item"] == "2(ii)/(iii)" and digital:
                score += 10
            if r["item"] == "2(ii)" and not digital and not cash:
                score += 3
            if r["item"] == "2(ii)" and cash:
                score -= 10
            if r["item"] == "2(iv)" and any(w in q for w in ("dhaba", "hut", "roadside", "street")):
                score += 10
        # construction / ADP: approval date and funding steer the row
        if r["item"] in ("11(a)", "11(b)", "44"):
            if any(w in q for w in ("adp", "government", "funded", "psdp")):
                score += 5
        if score > 0:
            scored.append((score, r))
    scored.sort(key=lambda sr: -sr[0])
    out = []
    for score, r in scored[:3]:
        out.append((r, round(score, 2), _why(r, q)))
    return out

def _why(row, q):
    if row["item"] == "s.9":
        return "standard rate: service not listed in the Second Schedule at a different rate"
    return f"Second Schedule serial {row['item']}: {row['service'][:80]}"

def compute_tax(amount_pkr, row):
    """Tax on a bill of amount_pkr under a table row. Returns (tax, note)."""
    if row.get("rate_basis") == "fixed_pkr_per_function":
        return float(row["rate_fixed_pkr"]), f"fixed Rs {row['rate_fixed_pkr']:,.0f} per function"
    pct = row["rate_percent"]
    return round(amount_pkr * pct / 100.0, 2), f"{pct}% of Rs {amount_pkr:,.0f}"

def find_amount(query):
    """First amount in the question, in rupees (float), or None.

    Handles "Rs 100,000", "Rs 1.5 lac", "1 lac", "2.5 lakh",
    "1 lac 50 thousand", "50 thousand", "1 crore", "Rs 3 million"
    and bare grouped numbers such as "100,000". See query_norm.
    """
    return parse_amount(query)


# Words that name how a bill was paid. Used to tell a payment-mode
# question ("paid by card", "in cash") from a question that names no
# payment mode at all, and to keep payment words out of the service
# context a follow-up inherits from the previous turn.
PAYMENT_WORDS = {"card", "cash", "wallet", "qr", "debit", "credit",
                 "prepaid", "online", "digital"}


def restaurant_payment_split(question, matches):
    """Both payment outcomes for a restaurant/hotel bill question.

    A restaurant bill has no single rate: Clarification I to serial 2
    charges 6% when payment is received digitally and the standard
    rate (15%, s.9) when payment is received in cash. So a question
    that names a restaurant/hotel service but no payment mode must be
    answered with both outcomes, not by guessing one. Returns
    (digital_row, cash_row) when the top lookup match is a restaurant
    row and the question names no payment mode; otherwise None. Both
    rows come from the rate table; nothing is invented.
    """
    q = normalize_query(question)
    if any(w in q for w in PAYMENT_WORDS):
        return None
    if not matches or matches[0][1] < 3:
        return None
    if matches[0][0]["item"] not in ("2(ii)", "2(ii)/(iii)"):
        return None
    digital = next((r for r in load_table() if r["item"] == "2(ii)/(iii)"), None)
    cash = standard_row()
    if digital is None or cash is None:
        return None
    return digital, cash


def prior_service_context(prior_question):
    """Service words a follow-up inherits from the previous turn.

    Returns the service nouns the user actually named in the prior
    question (e.g. "restaurant"), or "" when the prior turn named no
    rate-table service. It intersects the prior question's tokens with
    the prior turn's top rate row's keywords, so only the service the
    user named is inherited, never the row's payment condition (a
    digital-payment row must not make a cash follow-up look digital).
    """
    matches = lookup(prior_question)
    if not matches or matches[0][1] < 3:
        return ""
    row = matches[0][0]
    qtokens = _tokens(normalize_query(prior_question))
    ctx = [kw for kw in row.get("keywords", [])
           if kw in qtokens and kw not in PAYMENT_WORDS and kw not in GENERIC]
    return " ".join(ctx)

def withholding_rate(service_kind=None, supplier_status=None, recipient=None):
    """Withholding percentage under Withholding Regulation 2024.

    Returns (percent, paragraph, reason). 100% = full withholding
    (para 5), 50% = para 6, 0% = not subject (para 4).
    """
    s = (service_kind or "").lower()
    sup = (supplier_status or "").lower()
    rec = (recipient or "").lower()
    if any(w in s for w in ("telecom", "banking", "courier")):
        return 0, "para 4", "telecom, banking and courier services are not subject to withholding"
    if any(w in s for w in ("advertisement", "advertising")):
        return 100, "para 5", "advertisement services are compulsorily liable to full withholding"
    if any(w in s for w in ("reduced rate", "reduced-rate", "reduced rate service")):
        return 100, "para 5", "reduced-rate services are compulsorily liable to full withholding"
    if any(w in sup for w in ("unregistered", "inactive", "non-active")):
        return 100, "para 5", "services by unregistered or inactive persons are compulsorily liable to full withholding"
    if any(w in rec for w in ("government", "federal", "provincial", "public sector")):
        return 100, "para 5", "services provided to Federal or Provincial Government departments or public sector institutions are compulsorily liable to full withholding"
    return 50, "para 6", "fifty percent in all other cases not covered under paragraphs 4 or 5"

def late_return_penalty(days_late):
    """s.53 serial 4. days_late: days past the due date."""
    if days_late <= 0:
        return 0, "filed on time, no penalty"
    if days_late <= 10:
        return 300 * days_late, f"Rs 300 per day for {days_late} days (filed within 10 days of the due date)"
    return 10000, "Rs 10,000 per tax period (return filed more than 10 days after the due date)"

def late_deposit_penalty(tax_payable, first_miscalculation=False):
    """s.53 serial 10."""
    if first_miscalculation:
        return 0, "no penalty: first miscalculation in the financial year"
    return max(50000, round(0.05 * tax_payable, 2)), "Rs 50,000 or 5% of the tax payable, whichever is higher"

def default_surcharge(tax_due, months_late, fraud=False):
    """s.54. months_late counts part-months as full months (Explanation-II).
    The period runs from the 16th day of the month following the due date."""
    months = max(0, math.ceil(months_late))
    rate = 0.36 if fraud else 0.24
    amount = round(tax_due * rate * months / 12.0, 2)
    return amount, f"{int(rate * 100)}% per annum on Rs {tax_due:,.0f} for {months} month(s) (part-month counts as a full month)"

def format_row(row):
    """One-line deterministic fact for the LLM prompt and the answer."""
    if row.get("rate_basis") == "fixed_pkr_per_function":
        rate = f"Rs {row['rate_fixed_pkr']:,.0f} per function"
    else:
        rate = f"{row['rate_percent']}%"
    ita = ("no input tax adjustment" if not row["input_tax_adjustable"]
           else "input tax adjustment not disallowed in the schedule text")
    return (f"VERIFIED FIGURE (rate table, do not override): {row['service'][:120]} - "
            f"{rate}, {ita}. Condition: {row['condition'][:200]} "
            f"Source: {row['source']}, effective {row['effective_from']}, PDF p.{row['source_page']}.")
