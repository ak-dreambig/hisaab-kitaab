# KPRA RAG - Workflow, Metadata and References
Date: 2026-12-01
Status: chunking and embedding in progress, Groq LLM to be plugged in by Aimal

## 1. What was analysed
Corpus: 14 unique documents, 582 rebuilt pages, 1,344,533 chars
- 3 originally readable: KPSTSA 2022 updated to Finance Act 2026 (117p, 347,676 chars), KP STS Act 2022 updated 2024 (92p), KP STS Regulations 2024 (83p)
- 11 OCR readable: Regulation 2017 (59p), Finance Act 2025 (63p), Finance Act 2019 (52p), Finance Act 2021 (22p), KPRA Act 2022 (14p), Finance Act 2020 (12p), Audit Rules 2019 (11p), Recovery Rules 2019 (10p), Withholding Regulation 2020 (10p), May 2026 schedule amendments (6p), Withholding amendments 2015 (3p)

Main Act structure (consolidated 2026, canonical):
- 14 chapters: I Preliminary, II Taxable Services, III Scope of Tax, IV Payment and Collection, V Registration, VI Invoicing, Book Keeping and Audit, VII Returns, VIII Appointment of Authorities, IX Offences, Penalties and Default Surcharge, X Appeals and Other Remedies, XI Recovery of Arrears, XII Agents, Representatives and E-Intermediaries, XIII General Administration, XIV Miscellaneous
- First Schedule: exemptions, negative list, 35 items (education, Sehat Card, government hospitals, exported IT services paid in foreign exchange, residential rent, etc, each with conditions)
- Second Schedule: Part I Tax Rates above Standard Rate (telecom 19.5% etc), Part II reduced / fixed rates (restaurants 10% cash / 6% card, construction 5%, health care 2%, IT 5%, etc). Tables are Sr.No / Description / Headings / Rate of Tax.
- Regulations 2024: 13 chapters, I Preliminary, II Registration and De-registration, III Filing of Returns, IV Adjustment of Input Tax, V Collection, VI Audit and Special Audit, VII Alternative Dispute Resolution, VIII Adjudication, Appeals, IX, X Electronic Intermediaries, XI Computerized System, XII Invoice Management, XIII Taxpayer's Authorized Representatives

Version status:
- Current: KPSTSA 2022 updated to Finance Act 2026, in force 1 July 2026; May 2026 Gazette schedule amendments; Regulations 2024; Withholding Regulation 2024 (supersedes 2020 in the zip)
- Historical only: Finance Acts 2019, 2020, 2021 (pre-2022 regime, KP Finance Act 2013), Audit/Recovery Rules 2019 (pre-2022), Withholding Regulation 2020, Withholding amendments 2015, STS Act 2022 updated 2024 (superseded by 2026 update)
- Standard rate 15% stable 2024-2026, telecom 19.5% stable. Reduced lines move every July and in May/June Gazette notifications.

## 2. Chunking rules
Chunk by legal unit, never by fixed token window alone:
- Act / KPRA Act: one section = one chunk. Keep the section heading, its subsections, and its amendment footnotes together. Example: s.9, s.53 serial 4, s.54, s.66-72.
- Schedules: one schedule line = one chunk. Keep description + headings + rate + condition together. Never split a line from its condition column. Example: Second Schedule item 45, online trading platforms, 5%.
- Regulations / Rules: one regulation / rule = one chunk, with its chapter and part in metadata.
- Finance Acts: one amendment clause = one chunk, e.g. "5. Amendment of section 11...". Keep the "In the X Act..." target in the chunk text.
- Tables: keep the table header row in every chunk from that table, so a rate chunk is readable alone.
- Target size: 300-800 words per chunk, overlap 1 heading line only, no overlap of body text. If a section is longer than 800 words, split at subsection (1), (2), keeping the section heading in each part.
- Gazette headers, distribution lists, signatures: excluded from chunks, they are not content.

## 3. Metadata schema (every chunk, no exceptions)
```json
{
  "chunk_id": "KPSTSA2026-s9-001",
  "document": "KP Sales Tax on Services Act 2022",
  "doc_short": "KPSTSA-2022",
  "doc_type": "Act",
  "file": "KPSTSA-2022-Updated-Finance-act-2026 (1).pdf",
  "chapter": "CHAPTER-III",
  "chapter_title": "Scope of Tax",
  "section_or_schedule_item": "s.9",
  "schedule": null,
  "schedule_part": null,
  "version_year": 2026,
  "amending_instrument": "Finance Act 2026",
  "effective_from": "2026-07-01",
  "effective_to": null,
  "status": "current",
  "rate_value": "15%",
  "rate_condition": "any taxable service not in First or Second Schedule",
  "input_tax_adjustable": true,
  "source_page": 12,
  "source_page_original": 12,
  "reference": "KP Sales Tax on Services Act 2022, s.9, as amended by Finance Act 2026, in force 1 July 2026"
}
```
Required fields for every chunk: document, doc_type, section_or_schedule_item, version_year, effective_from, status, source_page, reference. Optional fields may be null, never omitted.
Status values: current, superseded, historical. Default retrieval excludes superseded and historical unless the user asks about a past tax period.

## 4. Reference format (shown with every response)
Every factual claim in an answer must carry a reference in this exact form:
`[Act/Regulation, Section/Schedule item, Amending instrument, Effective date, Page]`

Examples:
- `KP Sales Tax on Services Act 2022, s.9, Second Schedule item 45, as inserted by Finance Act 2026, in force 1 July 2026, p. 41`
- `KP Sales Tax on Services Act 2022, s.53 serial 4, penalty table as substituted by Finance Act 2026, in force 1 July 2026`
- `KP STS Regulations 2024, reg. 4-5, registration, in force 2024`
- `KP STS Special Procedure (Withholding) Regulation 2024, para 3, notified 8 Nov 2024, gazetted 3 Jan 2025`

An answer with no reference is not a valid answer. If no chunk supports a claim, say "not stated in the material provided" and do not invent it.

## 5. Embedding plan
Stage 1 (now, no key needed):
- Local free embeddings: sentence-transformers all-MiniLM-L6-v2, 384 dimensions, if it downloads. Fallback: TF-IDF / BM25, saved alongside so retrieval works with no model download.
- Save: chunks.jsonl, embeddings.npz, plus a loader mapping chunk_id to vector. Rebuild embeddings only when chunks change, never on every query.
- Hybrid retrieval: BM25 (exact section numbers, rates, Rs amounts, "s.53", "item 45") + vector (meaning, e.g. "restaurant card payment rate"). Combine scores, then filter by status and effective date.

Stage 2 (when Aimal sends the Groq key):
- LLM: Groq free API, OpenAI-compatible endpoint, model llama-3.3-70b-versatile, fallback llama-3.1-8b-instant. Key from env GROQ_API_KEY only, never in code or files.
- LLM job: only summarise and explain the retrieved chunks, in plain language, with the reference format above attached to every claim. It must not add rates, dates, or thresholds from memory. If retrieved chunks disagree, it must surface the conflict.
- No-key mode: the system still works extractively, returning the top chunks verbatim with references, so the RAG is usable before the key arrives.

Free LLM alternatives if Groq is unavailable: Google Gemini free tier, Together AI free credits, Hugging Face Inference API free tier. Same prompt contract, same citation rule, swap only the client.

## 6. Retrieval workflow (step by step)
1. Parse the question: extract service, corporate status, payment mode, approval date, supply date, place of supply, tax period. Ask for the missing fact if the rate depends on it (e.g. card vs cash, corporate vs non-corporate, ADP approval date).
2. Retrieve: hybrid BM25 + vector, top 20, then filter status=current and effective_from <= supply_date <= effective_to (when a date is given).
3. Rerank: prefer same document family (Act over secondary summary), prefer schedule line chunks for rate questions, prefer section chunks for procedure questions.
4. Conflict check: if top chunks give different rates for the same item, stop and show both with their effective dates, do not pick one silently.
5. Answer: short summary first, then the working (rate, condition, calculation if any, computed by code from the structured rate table, not by the LLM), then Sources with the full reference format, then a disclaimer: information from KPRA law, not legal advice, confirm with KPRA or a tax adviser.
6. Log: question, retrieved chunk ids, answer, user feedback, so bad retrievals can be fixed by chunking, not by editing answers.

## 7. Rate table (deterministic, not LLM memory)
Build a structured table from the Second Schedule (current version only): service, schedule item, rate, condition, input_tax_adjustable, effective_from/to. Penalties and surcharge (s.53, s.54) also as code: late return Rs 10,000 per period or Rs 300/day within 10 days, default surcharge 24% p.a., 36% for fraud, part-month counts as full month. The LLM explains, code calculates.

## 8. Evaluation
25 questions from research (registration, rates, invoicing, withholding, audit, appeals, cross-province), plus date-shifted variants (June 2026 vs August 2026) and corporate vs non-corporate variants. Pass mark: correct chunk in top 3, correct rate, correct reference, no invented fact. Save to eval-results.md.

## 9. What to do when a new Gazette arrives
1. Add the PDF to clean-corpus/, OCR if scanned, rebuild readable PDF.
2. Chunk only the amended sections/schedule lines, mark old chunks superseded with effective_to set to the day before the new instrument.
3. Re-embed only new/changed chunks, keep chunk_ids stable for unchanged chunks.
4. Update the rate table, re-run the evaluation set.
