# KPRA RAG - Plan v1
Date: 2026-12-01
Corpus: KPRA.zip, 15 files, 557 pages (14 unique docs)
Status: audit done, research done, OCR batch running for 265 scanned pages

## 1. Corpus inventory
Readable already (292 pages, real text):
- KPSTSA-2022-Updated-Finance-act-2026 (1).pdf - 117p - CANONICAL current law
- KP-STS-ACT-2022-Updated-2024.pdf - 92p
- KP-STS-regulations-2024.pdf - 83p

Scanned, OCR needed (265 pages inc duplicate):
- KPRA-Sales-Tax-on-Services-Regulation-2017-1-1.pdf - 59p
- kp-finance-act-2025.pdf - 63p
- kp-finance-act-2019-gazetted.pdf - 52p
- kp-finance-act-2021-1.pdf - 22p
- The-KP-Revenue-Authority-Act-2022-Gazetted.pdf - 14p
- kp-finance-act-2020.pdf - 12p
- kp-sts-audit-rules-2019-1 (1).pdf - 11p
- kp-sts-recovery-rules-2019-1 (1).pdf - 10p
- kp-sts-withholding-regulation-2020-2.pdf - 10p
- kpsts-act-2022-amendments-first-second-schedules-may-2026.pdf - 6p
- Amendments-in-KP-STS-Special-Procedure-Withholding-Regulation-2015-1-1.pdf - 3p (x2, duplicate)

Outputs:
- readable/text/<slug>.txt - raw OCR text per file, with original page markers
- readable/pdf/<slug>-readable.pdf - clean rebuilt PDF, headings detected, footer with source + page

## 2. What KPRA is (research summary)
- Khyber Pakhtunkhwa Revenue Authority, KPRA Act 2022, s.3. Collects provincial sales tax on services only.
- Charging Act: KP Sales Tax on Services Act 2022 (Act XIX of 2022).
- Negative list since Finance Act 2025: every service taxable unless in First Schedule exemptions.
- Standard rate 15%, telecom 19.5%. Second Schedule reduced/fixed rates, no input tax adjustment on reduced rates.
- Filing monthly: pay 15th, return 18th next month. Withholding generally 50%, 100% for ads, unregistered, government, reduced-rate services.
- Penalties s.53 wholly substituted by Finance Act 2026. Default surcharge s.54: 24% p.a., 36% for fraud.
- Appeals: Collector (Appeals) 30 days, Tribunal if over Rs 5m (s.70A), 60 days.
- E-invoicing: RIMS for restaurants/hotels, new s.34A (Finance Act 2026) widens to any specified service, vendor liability.
- FBR registration does NOT satisfy KPRA, and vice versa. Place of supply is the hard cross-province problem.

## 3. Source hierarchy (enforce in retrieval)
1. Consolidated KPSTSA 2022 updated to Finance Act 2026 - current law
2. Gazette notifications: 13 May 2026 schedule amendments, Finance Act 2026 Gazette
3. Regulations 2024 / Withholding Regulation 2024
4. Older Finance Acts / Audit and Recovery Rules 2019 - historical only, never answer a 2026-27 question from these

## 4. Metadata per chunk (minimum)
- document, doc_type (Act / Regulation / Rule / Finance Act / Gazette)
- section_or_schedule_item (e.g. s.9, s.53 serial 4, Second Schedule item 45)
- version_year, amending_instrument
- effective_from, effective_to, status (current / superseded / historical)
- rate_value, rate_condition (corporate status, payment mode, approval date)
- input_tax_adjustable (yes/no)
- source_page, source_file

## 5. Chunking
- Act: one section = one chunk, keep amendment footnotes attached
- Schedules: one schedule line = one chunk, keep condition column attached, never split a line
- Regulations/Rules: one regulation/rule = one chunk
- Do not chunk across a schedule line boundary

## 6. Retrieval rules
- Default filter: status=current, effective_from <= supply_date <= effective_to (when user gives a date)
- Superseded chunks excluded by default, exposed only for past-period questions
- Every answer: cite section + schedule item + amending instrument + effective date
- If retrieved chunks disagree on a rate, surface the conflict, do not pick silently
- Deterministic calculator for rates, penalties, surcharge, from a structured rate table derived from the Second Schedule. LLM explains and cites, never multiplies from memory.

## 7. Evaluation set
25 realistic questions collected in research (registration, rates, invoicing, withholding, audit, appeals, cross-province, change of law), plus:
- date-shifted variants (June 2026 vs August 2026)
- corporate vs non-corporate variants
- card vs cash variants

## 8. Stack options (to decide with Aimal)
Option A - simple, local, no cost: Python, sentence-transformers embeddings, Chroma or FAISS, local LLM or API LLM for answering, Streamlit / FastAPI front end.
Option B - hosted: OpenAI / Gemini embeddings + vector store, same chunking/metadata, faster to ship.
Option C - KPRA portal style: web app with chat UI, source citations with page links, admin upload for new Gazette notifications.

Recommendation: start with A for the prototype, keep the chunk/metadata schema identical so it ports to B/C. Keep the rate table as code, not as LLM memory.

## 9. Risks
- OCR errors in numbers/dates are the most dangerous failure. Second-pass verification of every rate/amount/date from OCR against the clean consolidated PDF.
- KPRA's own FAQ/site is stale in places (still cites 2013 regime). Gazette + consolidated Act outranks FAQ.
- Rates change every July, plus May/June Gazette notifications. Every answer needs an effective date.
- No legal advice disclaimer on every answer. Appeals have hard 30/60 day limits.

## 10. Next steps after OCR finishes
1. Quality check OCR: per-page char counts, low-confidence pages list, manual check of rates/dates tables
2. Build clean corpus: text files for all 14 unique docs + readable PDFs
3. Extract structured rate table from Second Schedule (current, May 2026 + Finance Act 2026)
4. Build prototype RAG with chunking + metadata above, test on 25 questions
5. Decide UI/hosting with Aimal
