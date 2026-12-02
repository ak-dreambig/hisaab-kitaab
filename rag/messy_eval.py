#!/usr/bin/env python3
"""Messy-prompt retrieval eval for the KPRA RAG.

Runs the prompts in messy_prompts.json through Retriever.search in
tfidf, blend and dense modes (k=5) and scores whether the designated
correct chunk is in the top 5. Also checks whether the deterministic
rate-table layer (rate_table.lookup / restaurant_payment_split /
prior_service_context) already saves the prompt even when retrieval
misses. Read-only: changes no retrieval default and pushes nothing.

A hit means the chunk the answer must cite is in the top 5:
- Second Schedule windows must come from the pp.70-98 printing; the
  p.99 reprint carries superseded figures and does NOT count.
- s.9 / s.53 hits must be the KPSTSA-2022-2026 Act section, not the
  same-numbered Regulation section.
"""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from retriever import Retriever
from rate_table import lookup, restaurant_payment_split, prior_service_context, PAYMENT_WORDS

BASE = pathlib.Path(__file__).parent


def chunk_matches(c, pred):
    if pred.get("doc") and c.get("short") != pred["doc"]:
        return False
    if pred.get("section_prefix") and not str(
        c.get("section_or_schedule_item", "")
    ).startswith(pred["section_prefix"]):
        return False
    if pred.get("schedule"):
        # Schedule windows are "Second Schedule" or "Second Schedule
        # items N-M" (grouped serials); both count, but only from the
        # pp.70-98 printing, never the p.99 reprint.
        if not str(c.get("section_or_schedule_item", "")).startswith(
            "Second Schedule"
        ):
            return False
        if (c.get("source_page") or 0) > pred.get("page_max", 98):
            return False
    t = (c.get("search_text") or c.get("text", "")).lower()
    for w in pred.get("text_all", []):
        if w.lower() not in t:
            return False
    any_list = pred.get("text_any", [])
    if any_list and not any(w.lower() in t for w in any_list):
        return False
    return True


def rank_of(results, targets):
    for i, c in enumerate(results):
        if any(chunk_matches(c, p) for p in targets):
            return i + 1
    return 0


def resolve(question, prior_question):
    """Mirror of backend services.resolve_question: a follow-up naming
    a payment mode but no service inherits the prior turn's service."""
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


def short_top(results):
    return [
        f"{c['short']} {c['section_or_schedule_item']} p.{c.get('source_page')} ({c['score']})"
        for c in results
    ]


def main():
    prompts = json.loads((BASE / "messy_prompts.json").read_text())
    r = Retriever()
    print(f"embeddings loaded: {r.emb is not None}")
    modes = ["tfidf", "blend", "dense"]
    rows = []
    for p in prompts:
        prior = p.get("prior_question")
        eff_q = resolve(p["question"], prior)
        row = {
            "id": p["id"],
            "question": p["question"],
            "prior_question": prior,
            "effective_question": eff_q,
            "expected_answer": p["expected_answer"],
            "expected_row": p.get("expected_row"),
            "target_note": p["target_note"],
            "modes": {},
        }
        for mode in modes:
            results, _info = r.search(eff_q, k=5, mode=mode)
            rk = rank_of(results, p["targets"])
            row["modes"][mode] = {
                "hit": rk > 0,
                "rank": rk,
                "top5": short_top(results),
            }
        # Deterministic layer: does the rate table already save this
        # prompt even if retrieval misses?
        matches = lookup(eff_q)
        top = matches[0] if matches else None
        split = restaurant_payment_split(eff_q, matches)
        det_saved = bool(
            top
            and top[1] >= 3
            and p.get("expected_row")
            and top[0]["item"] == p["expected_row"]
        ) or bool(split and p.get("expected_row") in ("2(ii)/(iii)", "2(ii)"))
        row["deterministic"] = {
            "top_row": top[0]["item"] if top else None,
            "top_score": round(top[1], 2) if top else None,
            "split": bool(split),
            "saved": det_saved,
        }
        rows.append(row)
        m = row["modes"]
        print(
            f"{p['id']} tfidf={'HIT' if m['tfidf']['hit'] else 'miss'}"
            f"(r{m['tfidf']['rank']}) blend={'HIT' if m['blend']['hit'] else 'miss'}"
            f"(r{m['blend']['rank']}) dense={'HIT' if m['dense']['hit'] else 'miss'}"
            f"(r{m['dense']['rank']}) det={'SAVED' if det_saved else 'no'}"
            f" (row {row['deterministic']['top_row']}, {row['deterministic']['top_score']})"
        )

    # M02 raw (no prior turn): the follow-up exactly as typed, no context.
    m02 = next(p for p in prompts if p["id"] == "M02")
    raw = {"id": "M02-raw", "question": m02["question"], "modes": {}}
    for mode in modes:
        results, _info = r.search(m02["question"], k=5, mode=mode)
        rk = rank_of(results, m02["targets"])
        raw["modes"][mode] = {"hit": rk > 0, "rank": rk, "top5": short_top(results)}
    print(
        f"M02-raw tfidf={'HIT' if raw['modes']['tfidf']['hit'] else 'miss'}"
        f"(r{raw['modes']['tfidf']['rank']}) blend={'HIT' if raw['modes']['blend']['hit'] else 'miss'}"
        f"(r{raw['modes']['blend']['rank']}) dense={'HIT' if raw['modes']['dense']['hit'] else 'miss'}"
        f"(r{raw['modes']['dense']['rank']})  [s.9 is injected for rate/cash questions, so this hit is the injection, not ranking]"
    )

    totals = {
        mode: sum(1 for row in rows if row["modes"][mode]["hit"]) for mode in modes
    }
    det_total = sum(1 for row in rows if row["deterministic"]["saved"])
    print(f"\nTOTALS (n={len(rows)}): " + "  ".join(f"{m} {totals[m]}/{len(rows)}" for m in modes))
    print(f"deterministic rate-table saves: {det_total}/{len(rows)}")
    out = {"totals": totals, "deterministic_saves": det_total, "n": len(rows),
           "rows": rows, "m02_raw": raw}
    (BASE / "messy_eval_results.json").write_text(json.dumps(out, indent=2))
    print("wrote messy_eval_results.json")


if __name__ == "__main__":
    main()
