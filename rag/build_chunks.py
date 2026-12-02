"""KPRA RAG - chunk builder.
Reads the cleaned corpus (3 original PDFs via PyMuPDF + 11 OCR text files),
splits by section / regulation / schedule item, writes chunks.jsonl.

Chunking rules (per RAG-PLAN.md):
- Acts/Regulations/Rules: one section = one chunk, amendment notes kept.
- Schedules: one schedule item = one chunk where the item boundary can be
  detected; otherwise a bounded window inside the schedule, labelled with
  the item numbers it covers. Never split a schedule line from its rate.
- Huge sections (e.g. s.2 Definitions, s.53 penalty table) are split into
  sub-chunks by sub-paragraph, labelled s.2 (part 1/3) etc.
- Gazette running headers are dropped. OCR masthead noise is dropped.
- Every chunk carries full metadata + a human-readable reference string.
"""
import json, pathlib, re, sys
import pymupdf

HOME = pathlib.Path.home()
BASE = HOME / "workspace/kpra-rag"
CLEAN = BASE / "clean-corpus"
OCR_TEXT = BASE / "readable/text"
OUT = BASE / "rag" / "chunks.jsonl"

# ---------------------------------------------------------------- doc meta
# status: current = in force now (2026-27); superseded = replaced by a later
# version of the same instrument; historical = pre-2022 regime / superseded
# by an instrument not in this corpus (e.g. Withholding Reg 2024).
# priority: 1 = canonical current law, 2 = current regulation/amendment,
# 3 = current amending act / older version of current law, 4 = historical.
DOCS = {
    "KPSTSA-2022-Updated-Finance-act-2026 (1).pdf": dict(
        document="KP Sales Tax on Services Act 2022 (consolidated, updated to Finance Act 2026)",
        short="KPSTSA-2022-2026", doc_type="Act", version_year=2026,
        amending_instrument="as amended by Finance Act 2025, Notification 13 May 2026 and Finance Act 2026",
        effective_from="2026-07-01", effective_to=None, status="current", priority=1),
    "KP-STS-ACT-2022-Updated-2024.pdf": dict(
        document="KP Sales Tax on Services Act 2022 (updated to Finance Act 2024)",
        short="KPSTSA-2022-2024", doc_type="Act", version_year=2024,
        amending_instrument="as amended by Finance Act 2024",
        effective_from="2024-06-06", effective_to="2026-06-30", status="superseded", priority=3),
    "KP-STS-regulations-2024.pdf": dict(
        document="KP Sales Tax on Services Regulation 2024 (KPRA Regulation No. III of 2024)",
        short="KP-STS-Regulations-2024", doc_type="Regulation", version_year=2024,
        amending_instrument="notified 22 Nov 2024, gazetted 3 Jan 2025",
        effective_from="2024-11-22", effective_to=None, status="current", priority=2),
    "kpsts-act-2022-amendments-first-second-schedules-may-2026-readable.pdf": dict(
        document="KP Sales Tax on Services Act 2022, First and Second Schedule amendments (Gazette Notification 13 May 2026)",
        short="KPSTSA-Schedules-May2026", doc_type="Gazette notification", version_year=2026,
        amending_instrument="Gazette Notification dated 13 May 2026",
        effective_from="2026-05-13", effective_to=None, status="current", priority=2),
    "kp-finance-act-2025-readable.pdf": dict(
        document="KP Finance Act 2025 (Act No. XVIII of 2025)",
        short="KP-Finance-Act-2025", doc_type="Finance Act", version_year=2025,
        amending_instrument="Finance Act 2025, assented 3 July 2025",
        effective_from="2025-07-01", effective_to=None, status="current", priority=3),
    "The-KP-Revenue-Authority-Act-2022-Gazetted.pdf": dict(
        document="KP Revenue Authority Act 2022 (Act No. XVIII of 2022)",
        short="KPRA-Act-2022", doc_type="Act", version_year=2022,
        amending_instrument="gazetted 12 June 2022",
        effective_from="2022-06-12", effective_to=None, status="current", priority=2),
    "the-kp-revenue-authority-act-2022-gazetted-readable.pdf": dict(
        document="KP Revenue Authority Act 2022 (Act No. XVIII of 2022)",
        short="KPRA-Act-2022", doc_type="Act", version_year=2022,
        amending_instrument="gazetted 12 June 2022",
        effective_from="2022-06-12", effective_to=None, status="current", priority=2),
    "kp-finance-act-2019-gazetted-readable.pdf": dict(
        document="KP Finance Act 2019",
        short="KP-Finance-Act-2019", doc_type="Finance Act", version_year=2019,
        amending_instrument="Finance Act 2019 (pre-2022 regime)",
        effective_from="2019-07-01", effective_to="2022-06-11", status="historical", priority=4),
    "kp-finance-act-2020-readable.pdf": dict(
        document="KP Finance Act 2020",
        short="KP-Finance-Act-2020", doc_type="Finance Act", version_year=2020,
        amending_instrument="Finance Act 2020 (pre-2022 regime)",
        effective_from="2020-07-01", effective_to="2022-06-11", status="historical", priority=4),
    "kp-finance-act-2021-1-readable.pdf": dict(
        document="KP Finance Act 2021",
        short="KP-Finance-Act-2021", doc_type="Finance Act", version_year=2021,
        amending_instrument="Finance Act 2021 (pre-2022 regime)",
        effective_from="2021-07-01", effective_to="2022-06-11", status="historical", priority=4),
    "kp-sts-audit-rules-2019-1-1-readable.pdf": dict(
        document="KP Sales Tax on Services (Audit) Rules 2019",
        short="KP-STS-Audit-Rules-2019", doc_type="Rules", version_year=2019,
        amending_instrument="notified 4 Mar 2020, under Finance Act 2013 (pre-2022 regime)",
        effective_from="2019-01-01", effective_to=None, status="historical", priority=4),
    "kp-sts-recovery-rules-2019-1-1-readable.pdf": dict(
        document="KP Sales Tax on Services (Recovery) Rules 2019",
        short="KP-STS-Recovery-Rules-2019", doc_type="Rules", version_year=2019,
        amending_instrument="under Finance Act 2013 (pre-2022 regime)",
        effective_from="2019-01-01", effective_to=None, status="historical", priority=4),
    "kp-sts-withholding-regulation-2024.pdf": dict(
        document="KP Sales Tax on Services Special Procedure (Withholding) Regulation 2024 (KPRA Regulation No. I of 2024)",
        short="KP-STS-Withholding-Reg-2024", doc_type="Regulation", version_year=2024,
        amending_instrument="notified 8 Nov 2024, gazetted 3 Jan 2025; amended by Withholding (Amendment) Regulation 2025 (notified 16 Jun 2025, gazetted 16 Jul 2025)",
        effective_from="2024-11-08", effective_to=None, status="current", priority=2),
    "kp-sts-withholding-regulation-2024-amendment-2025.pdf": dict(
        document="KP Sales Tax on Services Special Procedure (Withholding) (Amendment) Regulation 2025 (KPRA Regulation No. 1 of 2025)",
        short="KP-STS-Withholding-Reg-2024-Amd2025", doc_type="Regulation", version_year=2025,
        amending_instrument="notified 16 Jun 2025, gazetted 16 Jul 2025, amending Withholding Regulation 2024 paras 4 and 8",
        effective_from="2025-06-16", effective_to=None, status="current", priority=2),
    "kp-sts-withholding-regulation-2020-2-readable.pdf": dict(
        document="KP Sales Tax on Services Special Procedure (Withholding) Regulation 2020",
        short="KP-STS-Withholding-Reg-2020", doc_type="Regulation", version_year=2020,
        amending_instrument="superseded by Withholding Regulation 2024 (KPRA Regulation No. I of 2024)",
        effective_from="2020-01-01", effective_to="2024-11-08", status="historical", priority=4),
    "amendments-in-kp-sts-special-procedure-withholding-regulation-2015-1-1-readable.pdf": dict(
        document="Amendments to KP STS Special Procedure (Withholding) Regulation 2015 (Notification, Mar 2018)",
        short="Withholding-Reg-2015-Amendments", doc_type="Regulation", version_year=2018,
        amending_instrument="Notification dated 14 Mar 2018 (pre-2022 regime)",
        effective_from="2018-03-14", effective_to="2024-11-08", status="historical", priority=4),
    "kpra-sales-tax-on-services-regulation-2017-1-1-readable.pdf": dict(
        document="KPRA Sales Tax on Services Regulation 2017 (KPRA Regulation No. IV of 2017)",
        short="KP-STS-Regulation-2017", doc_type="Regulation", version_year=2017,
        amending_instrument="notified 31 Oct 2017, under Finance Act 2013 (pre-2022 regime)",
        effective_from="2017-10-31", effective_to="2024-11-22", status="historical", priority=4),
}

GAZETTE_RE = re.compile(r'KHYBER PAKHTUNKHWA GOVERNMENT GAZ', re.I)
CHAPTER_RE = re.compile(r'^\s*(CHAPTER|Chapter)\s*[-–—\s]*([IVX0-9]+)\s*(.*)$')
# Section heading, PyMuPDF style: "9.\nScope of tax..."  or OCR style:
# "9. Scope of tax and allied matters.---(1) ..." / "9. Scope...:--"
SECTION_RE = re.compile(
    r'(?m)^\s*(\d{1,3}[A-Z]?)\s*\.\s*\n?\s*'
    r'([A-Z][A-Za-z0-9 ,;:\-\(\)&/\'’]{3,90}?)'
    r'\s*(?:---|\.\s*---|\s*--\s*|:--\s*|\.\s*--\s*|—\s*)\s*'
)
SCHED_RE = re.compile(r'(?i)(FIRST SCHEDULE|SECOND SCHEDULE)')

def clean_line(line):
    return re.sub(r'\s+', ' ', line).strip()

def extract_text_with_pages(pdf_path):
    """Return list of (page_no, text) from a PDF via PyMuPDF."""
    doc = pymupdf.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        pages.append((i + 1, page.get_text()))
    doc.close()
    return pages

def load_ocr_text(txt_path):
    """OCR txt files have '--- Page N ---' markers."""
    raw = txt_path.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r'\n--- Page (\d+) ---\n', raw)
    pages = []
    if len(parts) > 1:
        for i in range(1, len(parts) - 1, 2):
            pages.append((int(parts[i]), parts[i + 1]))
    else:
        pages.append((1, raw))
    return pages

def pages_to_lines(pages):
    """Flatten pages to (page_no, line) list, dropping gazette furniture."""
    out = []
    for pno, text in pages:
        for line in text.split("\n"):
            line = clean_line(line)
            if not line:
                continue
            if GAZETTE_RE.search(line):
                continue
            if re.match(r'^FOR THE EXTRAORDINARY GAZETTE ISSUE OF', line, re.I):
                continue
            if re.match(r'^\d{1,4}\s*$', line):  # lone page numbers
                continue
            out.append((pno, line))
    return out

def split_sections(lines, allow_schedule=True):
    """Split (page,line) list into sections by heading regex.
    Returns list of dicts: {chapter, section_no, title, start_page, lines}.
    Text before the first heading is a preamble chunk."""
    # Join lines with a marker so headings spanning a line break are found.
    # We work line by line: a heading is a line matching SECTION_RE start,
    # or a line that is just "9." followed by a title line.
    sections = []
    cur = {"chapter": "", "section_no": "", "title": "Preamble", "start_page": lines[0][0] if lines else 1, "lines": []}
    i = 0
    chapter = ""
    while i < len(lines):
        pno, line = lines[i]
        m_ch = CHAPTER_RE.match(line)
        if m_ch:
            chapter = f"Chapter {m_ch.group(2)}" + (f" - {clean_line(m_ch.group(3))}" if m_ch.group(3) else "")
            cur["lines"].append((pno, line))
            i += 1
            continue
        # Bare schedule heading starts a new section (the schedule table).
        # Only in Acts / Finance Acts / Gazette notifications: in Regulations
        # the words "Second Schedule" appear inside forms and must not
        # swallow the rest of the document.
        m_sched = re.match(r'^\[?(FIRST|SECOND) SCHEDULE\]?\s*$', line, re.I)
        if m_sched and allow_schedule:
            if cur["lines"]:
                sections.append(cur)
            cur = {"chapter": chapter, "section_no": "",
                   "title": f"{m_sched.group(1).title()} Schedule",
                   "start_page": pno, "lines": [(pno, line)]}
            i += 1
            continue
        # PyMuPDF style: line is just "9." then the title on the next line(s).
        # The title may end with ".--" (not ".---"), may be split across
        # several short lines ("Obligation / to / produce / documents ..."),
        # and may start with "[" ("[Delegation] of powers"). The old code
        # only accepted a title line ending in "---", so s.4, s.12, s.13,
        # s.15, s.17, s.26, s.44, s.50, s.61, s.78 and s.86 were missed and
        # merged into the previous section. Join up to 4 following lines
        # and look for a title ending in --- / -- / .-- / :-- / em-dash.
        m_num = re.match(r'^(\d{1,3}[A-Z]?)\s*\.\s*$', line)
        if m_num and i + 1 < len(lines):
            joined = " ".join(lines[j][1] for j in range(i + 1, min(i + 5, len(lines))))
            m_title = re.match(
                r'^\[?([A-Z][^\n]{3,100}?)\s*(?:\.\s*---|---|\.\s*--|--|:--\s*|—\s*)', joined)
            if m_title:
                title = clean_line(m_title.group(1)).rstrip('.').strip()
                # reject table serials / body lines, not headings:
                # "Where a person...", "Sr.", another bare number, etc.
                if (not re.match(r'^(The|Where|If|Any|No|In|On|For|Subject|Sr\.?|S\.?)\b', title)
                        and not re.match(r'^\d', title) and len(title) >= 4):
                    # how many lines did the title span?
                    span = 1
                    acc = ""
                    for j in range(i + 1, min(i + 5, len(lines))):
                        acc = (acc + " " + lines[j][1]).strip() if acc else lines[j][1]
                        span = j - i
                        if re.search(r'(?:---|--|:--|—)', lines[j][1]):
                            break
                    if cur["lines"]:
                        sections.append(cur)
                    cur = {"chapter": chapter, "section_no": m_num.group(1),
                           "title": title,
                           "start_page": pno,
                           "lines": [(pno, line)] + lines[i + 1:i + 1 + span]}
                    i += 1 + span
                    continue
        # OCR-corrupted number: "i Short title...", "rm Amendment of...",
        # "as Amendment of...", "Te Amendment of..." - the section number
        # was misread as 1-3 letters. The heading verb phrase is the signal.
        m_ocr = re.match(
            r'^\S{1,3}\s+((?:Short title, extent and commencement|Amendment of|Amendment in|Substitution of|Insertion of|Repeal and savings)[^\n]{3,90}?)\s*(?:\.\s*---|---|\s--\s*|:--\s*|—\s*)', line)
        if m_ocr:
            title = clean_line(m_ocr.group(1)).rstrip('.')
            if cur["lines"]:
                sections.append(cur)
            cur = {"chapter": chapter, "section_no": "",
                   "title": title, "start_page": pno, "lines": [(pno, line)]}
            i += 1
            continue
        # Split title: "10. Procedure for accounting ... under" on one
        # line, "different accounting systems ... .-- (1) ..." on the
        # next. No separator on the first line, so the inline match
        # below misses it entirely (this was s.10 of the Withholding
        # Regulation 2024). Join with the next line and look for the
        # separator there. Schedule item lines never carry a .-- / ---
        # separator, so they do not trigger this.
        m_split = re.match(r'^(\d{1,3}[A-Z]?)\s*\.\s+([A-Z][^\n]{3,})$', line)
        if m_split and not re.search(r'(?:---|--|:--|—)', line) and i + 1 < len(lines):
            joined_next = " ".join(lines[j][1] for j in range(i + 1, min(i + 3, len(lines))))
            m2 = re.match(r'^(.+?)\s*(?:\.\s*---|---|\.\s*--|\s--\s*|:--\s*|—\s*)', joined_next)
            if m2:
                title = clean_line((m_split.group(2) + " " + m2.group(1)).strip()).rstrip('.')
                if 4 <= len(title) <= 180 and not re.match(r'^(The (Secretary|Principal|Director)|PSO to|All )', title):
                    if cur["lines"]:
                        sections.append(cur)
                    cur = {"chapter": chapter, "section_no": m_split.group(1),
                           "title": title, "start_page": pno,
                           "lines": [(pno, line), lines[i + 1]]}
                    i += 2
                    continue
        # OCR / inline style: "9. Scope of tax...---(1) ..."
        # Title may contain dots ("Act No. V of 1958"), so allow '.' in
        # the title and let the lazy match stop at the ".---" separator.
        m_sec = re.match(
            r'^(\d{1,3}[A-Z]?)\s*\.\s+\[?\s*(.+?)\s*(?:\.\s*---|---|\.\s*--|\s--\s*|:--\s*|—\s*)', line)
        if m_sec and m_sec.group(2).strip() and m_sec.group(2).strip()[0].isupper() and 3 <= len(m_sec.group(2).strip()) <= 140:
            title = clean_line(m_sec.group(2)).rstrip('.')
            # reject distribution lists / table rows masquerading as sections
            if not re.match(r'^(The (Secretary|Principal|Director)|PSO to|All |Secretary|Director )', title):
                if cur["lines"]:
                    sections.append(cur)
                cur = {"chapter": chapter, "section_no": m_sec.group(1),
                       "title": title, "start_page": pno, "lines": [(pno, line)]}
                i += 1
                continue
        cur["lines"].append((pno, line))
        i += 1
    if cur["lines"]:
        sections.append(cur)
    return sections

def split_schedule_region(text, start_page):
    """Split a schedule block into per-item chunks, working line by line
    (the table text is fragmented, so item starts are lines like
    '12. Digital or IT-based services...' or '1 Services provided by...').
    Returns [(item_no, item_title, body)] or [] if too few items found,
    in which case the caller falls back to bounded windows."""
    items = []
    cur = None
    pat = re.compile(r'^\s*(\d{1,3})\s*[\.,]\s+([A-Z][^\n]{8,160})$')
    for line in text.split("\n"):
        m = pat.match(line.strip())
        if m:
            if cur is not None:
                items.append(cur)
            cur = [m.group(1), m.group(2).strip(), line.strip()]
        elif cur is not None:
            cur[2] += " " + line.strip()
    if cur is not None:
        items.append(cur)
    items = [(n, t, b) for n, t, b in items if len(b) >= 40]
    return items if len(items) >= 5 else []

def extract_rates(text):
    """Find percent / Rs amounts in a chunk, for the rate metadata fields."""
    rates = sorted(set(re.findall(r'(\d+(?:\.\d+)?\s*(?:per cent|percent|%))', text, re.I)))
    amounts = sorted(set(re.findall(r'Rs\.?\s*[\d,]+(?:\.\d+)?', text)))[:5]
    return rates, amounts

def make_chunk(meta, source_file, section_label, title, chapter, text, start_page, end_page, chunk_kind, extra=None):
    text = re.sub(r'\s+', ' ', text).strip()
    rates, amounts = extract_rates(text)
    ref = f"{meta['document']}, {section_label}"
    if meta.get("amending_instrument"):
        ref += f", {meta['amending_instrument']}"
    if meta.get("effective_from"):
        ref += f", in force {meta['effective_from']}"
    chunk = {
        "id": "",  # filled by caller
        "document": meta["document"],
        "short": meta["short"],
        "doc_type": meta["doc_type"],
        "section_or_schedule_item": section_label,
        "title": title,
        "chapter": chapter or "",
        "version_year": meta["version_year"],
        "amending_instrument": meta["amending_instrument"],
        "effective_from": meta["effective_from"],
        "effective_to": meta["effective_to"],
        "status": meta["status"],
        "priority": meta["priority"],
        "source_page": start_page,
        "source_page_end": end_page,
        "source_file": source_file,
        "chunk_kind": chunk_kind,
        "rate_values": rates,
        "amount_values": amounts,
        "reference": ref,
        "text": text,
    }
    if extra:
        chunk.update(extra)
    return chunk

def chunk_document(source_file, meta, pages):
    lines = pages_to_lines(pages)
    if not lines:
        return []
    allow_schedule = meta["doc_type"] in ("Act", "Finance Act", "Gazette notification")
    sections = split_sections(lines, allow_schedule=allow_schedule)
    chunks = []
    for sec in sections:
        body = " ".join(l for _, l in sec["lines"])
        start_page = sec["lines"][0][0]
        end_page = sec["lines"][-1][0]
        title = sec["title"]
        # Schedule regions: ONLY when the section heading itself IS a
        # schedule ("First Schedule" / "Second Schedule" exactly). A mere
        # mention inside a title - s.12 "Power to amend the Second
        # Schedule" - must not turn that section into a schedule window;
        # that bug deleted s.12 from the index.
        if re.match(r'^(First|Second) Schedule\b', title, re.I):
            sched_name = "First Schedule" if "FIRST" in title.upper() else "Second Schedule"
            sched_text = "\n".join(l for _, l in sec["lines"])
            items = split_schedule_region(sched_text, start_page)
            # Use per-item chunks only when they are well-formed: they must
            # cover most of the schedule text and no item may be a huge
            # table dump (item starts are sparse in the extracted tables,
            # so a 13k-char "item" means the boundary detection failed).
            # Otherwise fall back to bounded windows, which preserve all text.
            coverage = sum(len(b) for _, _, b in items) / max(len(sched_text), 1) if items else 0
            if items and coverage >= 0.8 and max(len(b) for _, _, b in items) <= 3000:
                for num, item_title, item_body in items:
                    label = f"{sched_name} item {num}"
                    chunks.append(make_chunk(meta, source_file, label, item_title, sec["chapter"],
                                             item_body, start_page, end_page, "schedule_item"))
                continue
            # fallback: window the schedule region
            for k in range(0, len(body), 1200):
                win = body[k:k + 1200]
                nums = re.findall(r'\b(\d{1,3})\s*[\.,]\s+[A-Z]', win)
                label = f"{sched_name} items {nums[0]}-{nums[-1]}" if len(nums) >= 2 else sched_name
                chunks.append(make_chunk(meta, source_file, label, title, sec["chapter"],
                                         win, start_page, end_page, "schedule_window"))
            continue
        label = f"s.{sec['section_no']}" if sec["section_no"] else title
        if sec["section_no"]:
            label = f"s.{sec['section_no']} {title}"
        # split huge sections: accumulate sub-paragraphs into ~1800-char
        # chunks (never one tiny sub-paragraph per chunk)
        if len(body) > 3500:
            parts = [p.strip() for p in re.split(r'(?=\([a-z]\)\s|\(\d+\)\s)', body) if len(p.strip()) > 40]
            # cap any single sub-paragraph (e.g. a penalty table) at 1800 chars
            capped = []
            for p in parts:
                if len(p) > 1800:
                    capped.extend(p[i:i + 1800] for i in range(0, len(p), 1800))
                else:
                    capped.append(p)
            parts = capped
            if len(parts) <= 1:
                parts = [body[i:i + 1800] for i in range(0, len(body), 1800)]
            acc, acc_list = "", []
            for p in parts:
                if acc and len(acc) + len(p) > 1800:
                    acc_list.append(acc)
                    acc = p
                else:
                    acc = (acc + " " + p).strip() if acc else p
            if acc:
                acc_list.append(acc)
            for j, part in enumerate(acc_list):
                chunks.append(make_chunk(meta, source_file, f"{label} (part {j+1}/{len(acc_list)})",
                                         title, sec["chapter"], part, start_page, end_page, "section_part"))
            continue
        chunks.append(make_chunk(meta, source_file, label, title, sec["chapter"],
                                 body, start_page, end_page, "section"))
    # Merge tiny fragments only (preamble scraps, heading-only lines).
    # NEVER merge a whole short section into the previous one: s.78 is
    # one sentence ("A registered person shall be responsible for any and
    # all acts done by his agent.") and merging it into s.77 deleted it
    # from the index entirely. That was the s.12/s.13/s.50/s.78/s.86 bug.
    merged = []
    for c in chunks:
        if merged and len(c["text"]) < 250 and c["title"] in ("Preamble",):
            merged[-1]["text"] += " " + c["text"]
            merged[-1]["source_page_end"] = c["source_page_end"]
        else:
            merged.append(c)
    return merged

OLD_S53_MARKER = "nine thousand rupees per tax period"

def demote_old_s53_table(all_chunks):
    """The consolidated Act PDF prints the s.53 penalty table TWICE: the
    current table substituted by Finance Act 2026 (serial 4, late return
    penalty ten thousand rupees, PDF p.34) and, a few pages later, the
    pre-2026 table (serial 3, nine thousand rupees, PDF p.41). Both were
    chunked as current s.53, so retrieval returned both and answers
    contradicted themselves. Mark the old-table parts (from the first
    part containing the old marker onward) superseded, so current-only
    retrieval sees only the Finance Act 2026 table. The old table stays
    in the corpus for --past queries."""
    s53 = [c for c in all_chunks
           if c["short"] == "KPSTSA-2022-2026"
           and c["section_or_schedule_item"].startswith("s.53 ")]
    start = next((i for i, c in enumerate(s53) if OLD_S53_MARKER in c["text"]), None)
    if start is None:
        print("s.53 old-table marker not found, nothing demoted")
        return 0
    note = ("pre-Finance Act 2026 penalty table, superseded by the substituted "
            "table in s.53 (Finance Act 2026)")
    n = 0
    for c in s53[start:]:
        c["status"] = "superseded"
        c["effective_to"] = "2026-06-30"
        c["amending_instrument"] = note
        c["reference"] = (f"{c['document']}, {c['section_or_schedule_item']}, "
                          f"{note}, in force {c['effective_from']}")
        n += 1
    print(f"s.53 old penalty table demoted: {n} parts superseded "
          f"(from {s53[start]['section_or_schedule_item']})")
    return n

def main():
    all_chunks = []
    counts = {}
    # 3 original PDFs (PyMuPDF text)
    for fname in ["KPSTSA-2022-Updated-Finance-act-2026 (1).pdf",
                  "KP-STS-ACT-2022-Updated-2024.pdf",
                  "KP-STS-regulations-2024.pdf",
                  "kp-sts-withholding-regulation-2024.pdf",
                  "kp-sts-withholding-regulation-2024-amendment-2025.pdf"]:
        meta = DOCS[fname]
        pages = extract_text_with_pages(CLEAN / fname)
        chunks = chunk_document(fname, meta, pages)
        counts[fname] = len(chunks)
        all_chunks.extend(chunks)
        print(f"{fname}: {len(chunks)} chunks, {len(pages)} pages")
    # 11 OCR text files (skip the duplicate amendment file in source-pdfs)
    ocr_map = {
        "amendments-in-kp-sts-special-procedure-withholding-regulation-2015-1-1.txt":
            "amendments-in-kp-sts-special-procedure-withholding-regulation-2015-1-1-readable.pdf",
        "kp-finance-act-2019-gazetted.txt": "kp-finance-act-2019-gazetted-readable.pdf",
        "kp-finance-act-2020.txt": "kp-finance-act-2020-readable.pdf",
        "kp-finance-act-2021-1.txt": "kp-finance-act-2021-1-readable.pdf",
        "kp-finance-act-2025.txt": "kp-finance-act-2025-readable.pdf",
        "kp-sts-audit-rules-2019-1-1.txt": "kp-sts-audit-rules-2019-1-1-readable.pdf",
        "kp-sts-recovery-rules-2019-1-1.txt": "kp-sts-recovery-rules-2019-1-1-readable.pdf",
        "kp-sts-withholding-regulation-2020-2.txt": "kp-sts-withholding-regulation-2020-2-readable.pdf",
        "kpra-sales-tax-on-services-regulation-2017-1-1.txt": "kpra-sales-tax-on-services-regulation-2017-1-1-readable.pdf",
        "kpsts-act-2022-amendments-first-second-schedules-may-2026.txt": "kpsts-act-2022-amendments-first-second-schedules-may-2026-readable.pdf",
        "the-kp-revenue-authority-act-2022-gazetted.txt": "the-kp-revenue-authority-act-2022-gazetted-readable.pdf",
    }
    for txt_name, pdf_name in ocr_map.items():
        meta = DOCS[pdf_name]
        pages = load_ocr_text(OCR_TEXT / txt_name)
        chunks = chunk_document(pdf_name, meta, pages)
        counts[pdf_name] = len(chunks)
        all_chunks.extend(chunks)
        print(f"{pdf_name}: {len(chunks)} chunks, {len(pages)} pages")
    demote_old_s53_table(all_chunks)
    # ids + search text
    for i, c in enumerate(all_chunks):
        c["id"] = f"chunk-{i:04d}"
        c["search_text"] = f"{c['document']} {c['section_or_schedule_item']} {c['title']} {c['chapter']} {c['text']}"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        for c in all_chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"\nTOTAL chunks: {len(all_chunks)}")
    print("By status:", {s: sum(1 for c in all_chunks if c['status'] == s) for s in ('current', 'superseded', 'historical')})
    print("By kind:", {k: sum(1 for c in all_chunks if c['chunk_kind'] == k) for k in set(c['chunk_kind'] for c in all_chunks)})
    print("Chars total:", sum(len(c['text']) for c in all_chunks))
    print("Wrote", OUT)

if __name__ == "__main__":
    main()
