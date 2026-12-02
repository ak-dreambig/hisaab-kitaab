"""Shared query normalisation for the KPRA RAG.

Both the deterministic rate lookup (rate_table.lookup) and the TF-IDF
retriever (retriever.Retriever.search) call normalize_query() on the
user's question before they tokenise it, so a colloquial question and
a formal one match the same rows and chunks. Two things are fixed:
- common misspellings that break exact matching (resturant -> restaurant)
- South Asian amounts (1 lac / 2.5 lakh / 1 lac 50 thousand) expanded
  to their rupee value, so the amount is a plain number downstream.

No rates, thresholds or figures live here; the only numbers are the
fixed South Asian unit values (1 lac = 100,000 and so on).
"""
import re

# South Asian / English amount units, in rupees. Plurals (lacs, crores)
# are accepted too; the lookup strips a trailing "s".
MULTIPLIERS = {
    "lac": 100000,
    "lakh": 100000,
    "crore": 10000000,
    "million": 1000000,
    "billion": 1000000000,
    "thousand": 1000,
    "hundred": 100,
}

_UNIT = r"(lacs?|lakhs?|crores?|millions?|billions?|thousands?|hundreds?)"
_NUM = r"(\d+(?:\.\d+)?)"

# Rs/PKR-prefixed amount, optional unit word: "Rs 100,000", "Rs 1.5 lac",
# "Rs 3 million". The digits group keeps commas for grouped numbers.
_RS_RE = re.compile(
    r"(?:rs\.?|pkr)\s*([\d,]+(?:\.\d+)?)\s*" + _UNIT + r"?", re.I)

# Word amount, optional compound second part: "1 lac", "2.5 lakh",
# "50 thousand", "1 lac 50 thousand", "1 crore".
_WORD_RE = re.compile(
    _NUM + r"\s*" + _UNIT +
    r"(?:\s+(?:and\s+)?" + _NUM + r"\s*(thousands?|hundreds?))?",
    re.I)

# Bare grouped number: "100,000", "1,00,000", "3,000,000". The grouping
# must be real (3-digit groups, or Indian 2-digit groups then a 3-digit
# group), so a year list like "2024, 2025" does not match.
_BARE_RE = re.compile(
    r"\b(?:\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3})(?:\.\d+)?\b")


def _unit_value(unit):
    """Rupee value of a unit word, accepting plurals. None when unknown."""
    if not unit:
        return None
    return MULTIPLIERS.get(unit.lower().rstrip("s"))


def _word_match_value(m):
    """Rupee value of a _WORD_RE match (main part plus compound part)."""
    total = float(m.group(1)) * _unit_value(m.group(2))
    if m.group(3):
        total += float(m.group(3)) * _unit_value(m.group(4))
    return total


def parse_amount(text):
    """First amount in the text, in rupees (float), or None.

    Handles "Rs 100,000", "Rs 1.5 lac", "1 lac", "2.5 lakh",
    "1 lac 50 thousand", "50 thousand", "1 crore", "Rs 3 million"
    and bare grouped numbers such as "100,000" or "1,00,000".
    A bare number without a comma or a unit word is not an amount:
    years ("2026"), day counts ("5 days") and percentages are ignored.
    """
    q = text or ""
    m = _RS_RE.search(q)
    if m:
        value = float(m.group(1).replace(",", ""))
        unit = _unit_value(m.group(2))
        return value * unit if unit else value
    m = _WORD_RE.search(q)
    if m:
        return _word_match_value(m)
    m = _BARE_RE.search(q)
    if m:
        return float(m.group(0).replace(",", ""))
    return None


# Common misspellings of service and legal terms that break exact
# matching. Applied on whole words only, so a correct word is never
# changed ("surcharg" only matches the typo, never "surcharge").
MISSPELLINGS = {
    "resturant": "restaurant",
    "restuarant": "restaurant",
    "restraunt": "restaurant",
    "restaraunt": "restaurant",
    "restorant": "restaurant",
    "resturants": "restaurants",
    "restuarants": "restaurants",
    "hottel": "hotel",
    "labratory": "laboratory",
    "govt": "government",
    "withold": "withhold",
    "witholding": "withholding",
    "invoise": "invoice",
    "accomodation": "accommodation",
    "beuty": "beauty",
    "constrution": "construction",
    "advertisment": "advertisement",
    "registartion": "registration",
    "threshhold": "threshold",
    "excemption": "exemption",
    "penelty": "penalty",
    "surcharg": "surcharge",
}


def _expand_amounts(q):
    """Replace word-amount phrases with their rupee value in digits."""
    def repl(m):
        value = _word_match_value(m)
        return str(int(value)) if value == int(value) else str(value)
    return _WORD_RE.sub(repl, q)


def normalize_query(text):
    """Normalised question for lookup and retrieval: lowercased, with
    common misspellings fixed and South Asian amounts expanded to
    rupee digits ("1 lac" -> "100000"). The meaning and the words are
    unchanged apart from those two fixes."""
    q = (text or "").lower()
    for wrong, right in MISSPELLINGS.items():
        q = re.sub(r"\b" + re.escape(wrong) + r"\b", right, q)
    q = _expand_amounts(q)
    return q
