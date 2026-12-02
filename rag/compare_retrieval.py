#!/usr/bin/env python3
"""Compare retrieval modes on the 25 eval questions:
TF-IDF only vs dense only vs 50/50 blend (the default).
Usage: python compare_retrieval.py
"""
import json, pathlib, sys
from collections import Counter
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from retriever import Retriever
from eval import score

BASE = pathlib.Path(__file__).parent

def run(mode):
    qs = json.loads((BASE / "eval_questions.json").read_text())
    r = Retriever()
    rows = []
    for q in qs:
        results, _ = r.search(q["question"], k=5,
                              include_past=q.get("include_past"), mode=mode)
        v = score(q, results)
        exp_doc, exp_sec = q["expected_doc"], q["expected_section"]
        recall = any(c["short"] == exp_doc or
                     any(k.lower() in c["search_text"].lower() for k in q["keywords"])
                     for c in results)
        rows.append({"id": q["id"], "verdict": v, "recall5": bool(recall),
                     "top": (f"{results[0]['short']} {results[0]['section_or_schedule_item']}"
                             if results else "none")})
    tally = Counter(x["verdict"] for x in rows)
    print(f"\n== {mode}: {dict(tally)}  top1-correct "
          f"{sum(1 for x in rows if x['verdict']=='correct')}/25, "
          f"top5-recall {sum(1 for x in rows if x['recall5'])}/25")
    for x in rows:
        if x["verdict"] != "correct":
            print(f"  {x['id']} {x['verdict']:8s} top: {x['top']}")
    return rows

if __name__ == "__main__":
    out = {}
    for mode in ("tfidf", "dense", "blend"):
        out[mode] = run(mode)
    (BASE / "retrieval-comparison.json").write_text(json.dumps(out, indent=2))
    print("\nWrote retrieval-comparison.json")
