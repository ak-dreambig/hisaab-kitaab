#!/usr/bin/env python3
"""KPRA RAG - command line.
Usage:
    python ask.py "What is the KPRA rate for a restaurant bill paid by card?"
    python ask.py "What was the rate in 2024?" --past
    python ask.py "..." --k 8
No API key needed: without GROQ_API_KEY it answers extractively from the
retrieved chunks. With Groq connected it answers via Groq (openai/gpt-oss-120b, fallback llama-3.3-70b-versatile).
"""
import argparse, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from retriever import Retriever, format_sources, DISCLAIMER
from llm_groq import answer
from rate_table import (lookup, compute_tax, find_amount, format_row,
                        late_return_penalty, late_deposit_penalty,
                        default_surcharge, restaurant_payment_split)

RATE_WORDS = ("rate", "percent", "%", "how much tax", "tax on", "tax for",
              "bill", "charge", "payable")
PENALTY_WORDS = ("penalty", "penalties", "late", "surcharge", "default")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question", help="question about KPRA sales tax on services")
    ap.add_argument("--k", type=int, default=5, help="chunks to retrieve (default 5)")
    ap.add_argument("--past", action="store_true",
                    help="include superseded / historical law (past tax periods)")
    ap.add_argument("--current-only", action="store_true",
                    help="force current law only, even if the question names a year")
    args = ap.parse_args()
    r = Retriever()
    include_past = True if args.past else (False if args.current_only else None)
    results, info = r.search(args.question, k=args.k, include_past=include_past)
    if not results:
        print("No relevant chunks found in the KPRA corpus.")
        print(DISCLAIMER)
        return
    # Deterministic facts: the table / code decides the numbers, the LLM
    # explains them. Every computed fact is BOTH printed as a
    # deterministic block AND passed to the LLM, so the prose can never
    # contradict the calculation (a Groq answer once said Rs 9,000 for a
    # late return while the correct s.53 figure is Rs 10,000, picked up
    # from a stray number in the penalty table text).
    qlow = args.question.lower()
    facts = []
    calc_lines = []
    rate_row = None
    if any(w in qlow for w in RATE_WORDS):
        matches = lookup(args.question)
        if matches and matches[0][1] >= 3:
            row = matches[0][0]
            rate_row = row
            split = restaurant_payment_split(args.question, matches)
            if split is not None:
                # Restaurant bill, no payment mode named: the rate depends
                # on how the bill is paid, so compute both outcomes
                # deterministically (6% by card, 15% standard rate in
                # cash) instead of guessing one. The digital row drives
                # the schedule-chunk injection below.
                digital_row, cash_row = split
                rate_row = digital_row
                rate_fact = (
                    format_row(digital_row)
                    + "\nThe rate depends on how the bill is paid: 6% when "
                    "paid digitally (card, wallet, QR, online banking), and "
                    "the standard rate of 15% when paid in cash "
                    "(Clarification I to serial 2).\n"
                    + format_row(cash_row))
                facts.append(rate_fact)
                amount = find_amount(args.question)
                if amount:
                    tax_d, note_d = compute_tax(amount, digital_row)
                    tax_c, note_c = compute_tax(amount, cash_row)
                    calc_lines.append(
                        f"Deterministic calculation (from the rate table, not from the LLM): "
                        f"by card Rs {amount:,.0f} x {note_d} = Rs {tax_d:,.2f}; "
                        f"in cash Rs {amount:,.0f} x {note_c} = Rs {tax_c:,.2f}. "
                        f"Sources: {digital_row['source']} and {cash_row['source']}.")
                else:
                    calc_lines.append(f"Deterministic rate (from the rate table, not from the LLM): {rate_fact}")
            else:
                rate_fact = format_row(row)
                # Close second match (within 1 point): the schedule itself
                # is ambiguous there (e.g. serial 16 legal services: 5%
                # general rate vs Rs 500 per case at filing). Pass both so
                # the answer presents the ambiguity instead of asserting one.
                if len(matches) > 1 and matches[1][1] >= matches[0][1] - 1.0:
                    rate_fact += ("\nAMBIGUOUS: a second table row also matches closely, "
                                  "present both and explain the difference:\n"
                                  + format_row(matches[1][0]))
                facts.append(rate_fact)
                amount = find_amount(args.question)
                if amount:
                    tax, note = compute_tax(amount, row)
                    calc_lines.append(
                        f"Deterministic calculation (from the rate table, not from the LLM): "
                        f"Rs {amount:,.0f} x {note} = Rs {tax:,.2f}. "
                        f"Source: {row['source']}, effective {row['effective_from']}.")
                else:
                    calc_lines.append(f"Deterministic rate (from the rate table, not from the LLM): {rate_fact}")
    # Deterministic penalty / surcharge when the question gives numbers
    if any(w in qlow for w in PENALTY_WORDS):
        m_days = re.search(r"(\d+)\s*days?\s*(late|after|past)", qlow)
        if m_days and "return" in qlow:
            pen, why = late_return_penalty(int(m_days.group(1)))
            facts.append(f"Verified figure (s.53 serial 4, KP Sales Tax "
                         f"on Services Act 2022, use this figure exactly): late return "
                         f"penalty is Rs {pen:,.0f}. {why}.")
            calc_lines.append(f"Deterministic penalty (s.53 serial 4): Rs {pen:,.0f}. {why}.")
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
                calc_lines.append(f"Deterministic default surcharge (s.54): Rs {sur:,.2f}. {why}.")
    rate_fact = "\n".join(facts) if facts else None
    # If a rate row drove the answer, make sure the Second Schedule window
    # it cites is among the sources (see services.py run_ask for why).
    if rate_row is not None:
        sched = r.schedule_chunk_for_row(rate_row)
        if sched is not None and all(c["id"] != sched["id"] for c in results):
            cc = dict(sched)
            cc["score"] = results[-1].get("score", 0) if results else 0
            k = args.k
            results = results[:k - 1] + [cc] if len(results) >= k else results + [cc]
    res = answer(args.question, results, rate_fact=rate_fact)
    print(f"Mode: {res['mode']}")
    if info.get("past_year"):
        print(f"Note: question mentions {info['past_year']}, past law included.")
    if calc_lines:
        print("-" * 70)
        for line in calc_lines:
            print(line)
    print("=" * 70)
    print(res["answer"])
    print("=" * 70)
    conflict = r.rate_conflict(results)
    if conflict:
        print("WARNING: " + conflict)
        print("-" * 70)
    print("Sources:")
    print(format_sources(results))
    print()
    print(DISCLAIMER)

if __name__ == "__main__":
    main()
