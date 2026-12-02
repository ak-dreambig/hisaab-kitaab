#!/usr/bin/env python3
"""Audit: every numbered section in the source text must have a chunk.
Extracts expected section numbers from the raw source (bare-number +
title headings, and inline 'N. Title---' headings), stopping before the
First Schedule (schedule item numbers are not sections), and compares
with the section numbers present in chunks.jsonl per document.
Usage: python audit_sections.py
Exit code 0 when the canonical Act and Regulations 2024 have zero gaps.
"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pymupdf
from build_chunks import DOCS, CLEAN, OCR_TEXT, load_ocr_text, extract_text_with_pages

def expected_sections(raw_text):
    """Return {number: title} for section headings in body text before
    the First Schedule."""
    # stop at first schedule (items there are not sections)
    m = re.search(r'(?im)^\s*\[?FIRST SCHEDULE', raw_text)
    if m:
        raw_text = raw_text[:m.start()]
    lines = [l.strip() for l in raw_text.split("\n")]
    found = {}
    i = 0
    while i < len(lines):
        line = lines[i]
        # bare number line + title on following line(s)
        if re.match(r'^\d{1,3}[A-Z]?\s*\.\s*$', line):
            joined = " ".join(lines[j] for j in range(i + 1, min(i + 5, len(lines))))
            mt = re.match(r'^\[?([A-Z][^\n]{3,100}?)\s*(?:\.\s*---|---|\.\s*--|--|:--\s*|—\s*)', joined)
            if mt:
                title = mt.group(1).strip().rstrip('.')
                if not re.match(r'^(The|Where|If|Any|No|In|On|For|Subject|Sr\.?|S\.?)\b', title) and len(title) >= 4:
                    found[line.strip().rstrip('.')] = title
                    i += 2
                    continue
        # split title: "10. Procedure ... under" then "different
        # accounting systems ... .-- (1) ..." on the next line
        ms = re.match(r'^(\d{1,3}[A-Z]?)\s*\.\s+([A-Z][^\n]{3,})$', line)
        if ms and not re.search(r'(?:---|--|:--|—)', line) and i + 1 < len(lines):
            joined_next = " ".join(lines[j] for j in range(i + 1, min(i + 3, len(lines))))
            m2 = re.match(r'^(.+?)\s*(?:\.\s*---|---|\.\s*--|\s--\s*|:--\s*|—\s*)', joined_next)
            if m2:
                title = (ms.group(2) + " " + m2.group(1)).strip().rstrip('.')
                if 4 <= len(title) <= 180:
                    found.setdefault(ms.group(1), title)
                    i += 2
                    continue
        # inline heading: "9. Scope of tax...---"
        mi = re.match(r'^(\d{1,3}[A-Z]?)\s*\.\s+\[?\s*(.+?)\s*(?:\.\s*---|---|\.\s*--|\s--\s*|:--\s*|—\s*)', line)
        if mi and len(mi.group(2).strip()) <= 140 and mi.group(2).strip()[0].isupper():
            title = mi.group(2).strip().rstrip('.')
            if not re.match(r'^(The (Secretary|Principal|Director)|PSO to|All )', title):
                found.setdefault(mi.group(1), title)
        i += 1
    return found

def chunk_sections(chunks, short):
    out = {}
    for c in chunks:
        if c["short"] != short:
            continue
        m = re.match(r's\.(\d+[A-Z]?)', c["section_or_schedule_item"])
        if m:
            out.setdefault(m.group(1), c["title"])
    return out

def main():
    chunks = [json.loads(l) for l in open(pathlib.Path(__file__).parent / "chunks.jsonl")]
    # source text per doc
    sources = {
        "KPSTSA-2022-2026": ("pdf", CLEAN / "KPSTSA-2022-Updated-Finance-act-2026 (1).pdf"),
        "KPSTSA-2022-2024": ("pdf", CLEAN / "KP-STS-ACT-2022-Updated-2024.pdf"),
        "KP-STS-Regulations-2024": ("pdf", CLEAN / "KP-STS-regulations-2024.pdf"),
        "KPRA-Act-2022": ("ocr", OCR_TEXT / "the-kp-revenue-authority-act-2022-gazetted.txt"),
        "KP-STS-Audit-Rules-2019": ("ocr", OCR_TEXT / "kp-sts-audit-rules-2019-1-1.txt"),
        "KP-STS-Recovery-Rules-2019": ("ocr", OCR_TEXT / "kp-sts-recovery-rules-2019-1-1.txt"),
        "KP-STS-Withholding-Reg-2024": ("pdf", CLEAN / "kp-sts-withholding-regulation-2024.pdf"),
        "KP-STS-Withholding-Reg-2020": ("ocr", OCR_TEXT / "kp-sts-withholding-regulation-2020-2.txt"),
        "KP-STS-Regulation-2017": ("ocr", OCR_TEXT / "kpra-sales-tax-on-services-regulation-2017-1-1.txt"),
    }
    total_missing = 0
    strict_missing = 0
    for short, (kind, path) in sources.items():
        if kind == "pdf":
            pages = extract_text_with_pages(path)
            raw = "\n".join(t for _, t in pages)
        else:
            pages = load_ocr_text(path)
            raw = "\n".join(t for _, t in pages)
        exp = expected_sections(raw)
        got = chunk_sections(chunks, short)
        missing = {n: t for n, t in exp.items() if n not in got}
        extra = {n: t for n, t in got.items() if n not in exp}
        print(f"\n{short}: expected {len(exp)} sections, in chunks {len(got)}, missing {len(missing)}")
        for n, t in sorted(missing.items(), key=lambda kv: int(re.sub(r'\D', '', kv[0]) or 0)):
            print(f"  MISSING s.{n} {t}")
        if extra:
            print(f"  extra in chunks (not in source headings): {sorted(extra)[:10]}")
        total_missing += len(missing)
        if short in ("KPSTSA-2022-2026", "KP-STS-Regulations-2024"):
            strict_missing += len(missing)
    print(f"\nTOTAL missing: {total_missing}; canonical Act + Regulations 2024 missing: {strict_missing}")
    return 0 if strict_missing == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
