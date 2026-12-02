# KPRA RAG - Prototype

Ask questions about Khyber Pakhtunkhwa sales tax on services (KPRA) and get
answers cited only from the KPRA documents in the corpus. Local, no paid API.

## What is in here

| File | What it is |
|---|---|
| `chunks.jsonl` | 1102 chunks, one per line, with full metadata (document, doc_type, section/schedule item, chapter, version_year, amending_instrument, effective_from/effective_to, status, source_page, source_file, reference, text) |
| `build_chunks.py` | Rebuilds `chunks.jsonl` from `../clean-corpus/` + `../readable/text/` |
| `audit_sections.py` | Checks every numbered section in the source text has a chunk; exits 0 when the canonical Act and Regulations 2024 have zero gaps (currently 0 missing in all 9 audited documents) |
| `retriever.py` | TF-IDF retriever (default), dense embeddings available via `mode="blend"` (50/50) or `mode="dense"`. Default: current law only. Past-period questions lift the filter. |
| `build_embeddings.py` | Builds dense embeddings (all-MiniLM-L6-v2, 384 dims) + TF-IDF index |
| `embeddings.npz` | Dense vectors (1102 x 384) + chunk ids + model name |
| `embeddings-meta.json` | Which embedding model was actually used (or the TF-IDF fallback) |
| `compare_retrieval.py` | TF-IDF vs dense vs blend on the 25 eval questions; results in `retrieval-comparison.json` |
| `tfidf_vectorizer.pkl`, `tfidf_matrix.npz` | TF-IDF index |
| `llm_groq.py` | Groq answer module, wired to the registered `custom.groq` connection (key stored securely, never in code). Primary model `openai/gpt-oss-120b`, fallback `llama-3.3-70b-versatile`, temperature 0.2, max_tokens 2048, User-Agent Mozilla/5.0 (Groq Cloudflare blocks urllib's default UA). Falls back to `GROQ_API_KEY` from env, then to an extractive answer from the sources. |
| `ask.py` | CLI: `python ask.py "your question"` |
| `app.py` | Streamlit UI |
| `eval_questions.json` | 25 realistic test questions |
| `eval.py`, `eval-results.md` | Retrieval evaluation |

## Corpus

16 unique documents, 568 pages, 1102 chunks, ~1.30M characters (630 current / 192 superseded / 280 historical; 498 whole sections, 359 section parts, 245 schedule windows).

## Section audit (2026-12-01)

`audit_sections.py` extracts every numbered section heading from the source
text (including split headings like a bare "4." line followed by the title)
and compares it with the chunks. Result: **zero missing sections** in the
canonical Act (90/90), Regulations 2024 (209/209), KPRA Act 2022 (23/23),
Audit Rules 2019 (11/11), Recovery Rules 2019 (26/26), Withholding
Regulation 2024 (16/16), Withholding Regulation 2020 (11/11) and
Regulation 2017 (7/7). Chunker bugs found and fixed by this audit: short
whole sections (s.12, s.13, s.50, s.78, s.86) were merged into the previous
section and deleted; any section whose title merely mentioned "Second
Schedule" (s.12) was misclassified as a schedule region; headings ending
".--" on the same line as body text were missed by the inline heading
regex (this hid most of the Withholding Regulation 2024 and many
Regulations 2024 sections); and titles split across two lines (Withholding
Regulation 2024 s.10, 156 chars) were missed until the chunker joined the
title across the line break.

## Retrieval comparison (2026-12-01, 25 questions)

| Mode | Top-1 correct | Top-5 recall |
|---|---|---|
| TF-IDF only (default) | 25/25 | 25/25 |
| Dense only (all-MiniLM-L6-v2) | 21/25 | 25/25 |
| 50/50 blend | 24/25 | 25/25 |

TF-IDF wins on this set: these are legal questions where exact terms
(section numbers, "withholding", "First Schedule") matter, and dense
similarity pulls in the wrong Part for place-of-supply (Q02) and deposit
(Q19) questions. Dense embeddings are kept for paraphrased queries where
exact terms do not match: pass `mode="blend"` to `Retriever.search`.
`compare_retrieval.py` reproduces the comparison.
- Canonical current law: KP Sales Tax on Services Act 2022, consolidated updated to Finance Act 2026 (117 pages, priority 1).
- Current: KP STS Regulations 2024, KPRA Act 2022, May 2026 schedule amendments, Finance Act 2025, Withholding Regulation 2024 and its 2025 amendment.
- Superseded: KP STS Act 2022 updated 2024.
- Historical only (pre-2022 regime, never used for 2026-27 answers by default): Finance Acts 2019-2021, Audit/Recovery Rules 2019, Withholding Regulation 2020, Withholding amendments 2015, Regulation 2017.

Source hierarchy is enforced by retrieval: current law first, historical chunks excluded unless the question asks about a past period (a year in the question, or `--past` / the UI checkbox).

## Install and run

```bash
cd ~/workspace/kpra-rag/rag
~/workspace/kpra-rag/.venv/bin/python -m pip install scikit-learn streamlit
# embeddings (optional, needs ~2 GB download the first time):
TMPDIR=~/tmp-pip ~/workspace/kpra-rag/.venv/bin/pip install sentence-transformers
~/workspace/kpra-rag/.venv/bin/python build_embeddings.py

# CLI - Groq is connected, no key needed from you
~/workspace/kpra-rag/.venv/bin/python ask.py "What is the KPRA rate for a restaurant bill paid by card?"
~/workspace/kpra-rag/.venv/bin/python ask.py "What was the rate in 2024?" --past

# Web UI
~/workspace/kpra-rag/.venv/bin/streamlit run app.py
```

## Groq connection

Groq is connected as `custom.groq` (verified 2026-12-01, `openai/gpt-oss-120b`
returned HTTP 200). `llm_groq.py` uses that connection via
`dynamic_credentials.add_surrogate_to_request` - the key is never in code,
files, env files or logs. If the surrogate path is unavailable in some
runtime, it falls back to `GROQ_API_KEY` from the environment, and then to
an extractive answer: quoting the top retrieved chunks verbatim with their
reference strings, and saying so in the mode line.

## How answers are kept honest

- Extractive-first: every factual claim must cite a retrieved chunk, using
  its `reference` string (document, section/schedule item, amending
  instrument, effective date, source page).
- If retrieved chunks disagree on a rate, the CLI/UI prints a conflict warning
  instead of picking one silently.
- Deterministic rate table (`rate_table.py` + `rate_table.json`, 85 rows,
  every row verified word for word against the Second Schedule PDF, see
  `rate_table_verify.md`): `ask.py` looks the rate up in the table first,
  prints a deterministic calculation block, and passes the table row to the
  LLM as a fact it must use exactly. The LLM explains; the table decides
  the rate. The same applies to penalties and surcharge: late-return
  penalty (s.53 serial 4: Rs 10,000 per period, Rs 300/day within 10 days),
  late-deposit penalty (s.53 serial 10: Rs 50,000 or 5%, whichever higher),
  default surcharge (s.54: 24% p.a., 36% fraud, part-month counts as a full
  month). Every computed figure is fed to the LLM as a fact AND printed as
  a deterministic block, because a Groq run once answered Rs 9,000 for a
  late return (a stray number in the old penalty table text) while the
  correct figure is Rs 10,000.
- s.53 duplicated table: the consolidated Act PDF prints the penalty table
  twice, the current Finance Act 2026 table (serial 4, ten thousand
  rupees, PDF p.34) and the pre-2026 table (serial 3, nine thousand
  rupees, PDF p.41). `build_chunks.py` demotes the old table's 8 parts
  (s.53 parts 11-18) to `superseded`, so current-only retrieval sees only
  the Finance Act 2026 table. The old table stays in the corpus for
  `--past` queries.
- Disclaimer on every answer: information from KPRA law, not legal advice.

## Add a new Gazette PDF later

1. Put the PDF in `../clean-corpus/` (if it is a scan, OCR it first with
   `../build_ocr.py` and put the readable PDF + `.txt` in `../readable/`).
2. Add its metadata to the `DOCS` dict in `build_chunks.py`
   (document, doc_type, version_year, amending_instrument, effective_from,
   status, priority). Set `status="current"` and `priority=1` only if it
   supersedes the canonical Act; otherwise priority 2.
3. If it supersedes an older document, change that document's `status` to
   `"superseded"` and set its `effective_to`.
4. Re-run:
   ```bash
   ~/workspace/kpra-rag/.venv/bin/python build_chunks.py
   ~/workspace/kpra-rag/.venv/bin/python build_embeddings.py
   ~/workspace/kpra-rag/.venv/bin/python eval.py
   ```

## Known limits (prototype)

- Schedules are stored as bounded windows (about 1200 chars) labelled with
  the item numbers they cover, not one chunk per schedule line: the schedule
  tables in the PDF extract with interleaved columns, so per-item boundaries
  could not be detected reliably (a 13k-char "item" meant the boundary had
  failed). The window text still contains the service, heading code and rate
  together, and the rate metadata is extracted per chunk.
- OCR text has errors in numbers and dates; every rate/amount/date from an
  OCR chunk should be checked against the clean consolidated PDF before
  legal reliance. The canonical 2026 Act is real text, not OCR.
- Groq is connected (`custom.groq`, no key needed in this runtime), so
  answers are generated prose cited from the chunks. If Groq is unreachable
  the answer falls back to extractive quotes from the chunks, and the mode
  line says so. Live-tested 2026-12-01 after the rate-table wiring:
  restaurant card Rs 100,000 = Rs 6,000 at 6% (deterministic block and
  Groq agree), restaurant cash Rs 100,000 = Rs 15,000 at 15% (agree),
  default surcharge Rs 100,000 for 3 months = Rs 6,000 at 24% p.a.
  (agree). Groq's wording still varies run to run on schedule rates, so
  the deterministic block is the authority, not the prose.
- Withholding Regulation 2024 (KPRA Regulation No. I of 2024, notified
  8 Nov 2024, gazetted 3 Jan 2025) and its 2025 amendment (notified 16 Jun
  2025, gazetted 16 Jul 2025, amending paras 4 and 8) were added to the
  corpus 2026-12-01 from kpra.gov.pk, so Q18/Q19 now answer from current
  law: para 4 exempt services (telecom, banking, courier), para 5 full
  withholding (advertisement, unregistered/inactive, government, reduced
  rate), para 6 fifty percent in all other cases, para 10 deposit under
  head B-02386.
- The corpus never says "QR code" (0 chunks): the RIMS/QR part of Q14 is
  unanswerable from these documents as worded.
- The parent's suggested expectation "Regulations 2024 s.118" for
  withholding is wrong: s.118 is the petroleum-transport Part's
  Applicability section, not withholding (that Part's withholding section
  is s.121). The eval expects Act s.14 instead.
