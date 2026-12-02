#!/usr/bin/env python3
"""KPRA RAG evaluation.
Runs the 25 realistic questions in eval_questions.json through the retriever
(top 5, current law by default) and scores retrieval honestly:
- correct: expected section/doc appears in the top chunk, or an expected
  keyword appears in the top chunk AND the expected doc is in the top 5.
- partial: expected doc or an expected keyword appears in the top 5,
  but not in the top chunk.
- wrong: neither the expected doc nor any expected keyword appears in top 5.
Writes eval-results.md (human readable) and eval-results.json.
This measures RETRIEVAL, not final LLM wording: a 'correct' here means the
right source was found, so a cited answer is possible.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from retriever import Retriever

BASE = pathlib.Path(__file__).parent

def score(q, results):
    top = results[0] if results else None
    exp_doc, exp_sec = q["expected_doc"], q["expected_section"]
    kws = [k.lower() for k in q["keywords"]]
    # acceptable alternative sources (e.g. Regulations s.18 is as good an
    # answer as Act s.21 for return filing) count as correct too.
    pairs = [(exp_doc, exp_sec)] + [(d, s) for d, s in q.get("acceptable", [])]
    def hit(c):
        kw = any(k in c["search_text"].lower() for k in kws)
        for d0, s0 in pairs:
            if c["short"] == d0 and (s0.lower() in c["section_or_schedule_item"].lower()
                                     or s0.lower() in c["title"].lower()):
                return True, True, kw
        if c["short"] == exp_doc:
            return True, False, kw
        return False, False, kw
    if top:
        d, s, kw = hit(top)
        if (d and s) or (d and kw):
            return "correct"
    for c in results:
        d, s, kw = hit(c)
        if d and (s or kw):
            return "partial"
    for c in results:
        _, _, kw = hit(c)
        if kw:
            return "partial"
    return "wrong"

def main():
    qs = json.loads((BASE / "eval_questions.json").read_text())
    r = Retriever()
    rows = []
    for q in qs:
        # gap questions (Q18/Q19) have no current-law source in the corpus:
        # they are scored with past law included and tallied separately.
        results, info = r.search(q["question"], k=5,
                                 include_past=q.get("include_past"))
        v = score(q, results)
        top = results[0] if results else None
        # top-5 recall: expected doc (or a keyword) anywhere in the top 5
        exp_doc, exp_sec = q["expected_doc"], q["expected_section"]
        recall = any(c["short"] == exp_doc or
                     any(k.lower() in c["search_text"].lower() for k in q["keywords"])
                     for c in results)
        rows.append({
            "id": q["id"], "group": q["group"], "question": q["question"],
            "expected": f"{q['expected_doc']} {q['expected_section']}",
            "verdict": v, "top5_recall": bool(recall),
            "gap": q.get("gap", ""),
            "top_chunk": (f"{top['short']} {top['section_or_schedule_item']} (p. {top['source_page']}, score {top['score']})") if top else "none",
            "top5": [f"{c['short']} {c['section_or_schedule_item']}" for c in results],
        })
        print(f"{q['id']} {v:8s} recall5={recall} top: {rows[-1]['top_chunk']}")
    from collections import Counter
    tally = Counter(x["verdict"] for x in rows)
    current = [x for x in rows if not x["gap"]]
    gap = [x for x in rows if x["gap"]]
    print("tally all:", tally)
    print(f"current-law questions: {Counter(x['verdict'] for x in current)} "
          f"top1-correct {sum(1 for x in current if x['verdict']=='correct')}/{len(current)}, "
          f"top5-recall {sum(1 for x in current if x['top5_recall'])}/{len(current)}")
    print(f"gap questions: {Counter(x['verdict'] for x in gap)}")
    (BASE / "eval-results.json").write_text(json.dumps({"tally": dict(tally), "rows": rows}, indent=2))
    md = ["# KPRA RAG - Retrieval Evaluation\n",
          "Top-5 retrieval, current law by default. Verdicts: correct = expected "
          "section/doc in the top chunk (or expected doc + keyword in top chunk); "
          "partial = expected doc or keyword in the top 5 but not top; "
          "wrong = neither in the top 5. This measures retrieval, not final wording.\n",
          f"## Tally: {dict(tally)}  (n={len(rows)})\n",
          f"Current-law questions (n={len(current)}): top-1 correct "
          f"{sum(1 for x in current if x['verdict']=='correct')}, top-5 recall "
          f"{sum(1 for x in current if x['top5_recall'])}.\n",
          f"Corpus-gap questions (n={len(gap)}): no current-law source exists in "
          "the corpus for these (2024 Withholding Regulation missing); they are "
          "scored with past law included and tallied separately.\n"]
    for row in rows:
        md.append(f"### {row['id']} [{row['group']}] - {row['verdict']} (top-5 recall: {row['top5_recall']})\n")
        md.append(f"Q: {row['question']}\n")
        md.append(f"Expected: {row['expected']}\n")
        if row["gap"]:
            md.append(f"Gap note: {row['gap']}\n")
        md.append(f"Top chunk: {row['top_chunk']}\n")
        md.append(f"Top 5: {'; '.join(row['top5'])}\n")
    (BASE / "eval-results.md").write_text("\n".join(md))
    print("Wrote eval-results.md / eval-results.json")

if __name__ == "__main__":
    main()
