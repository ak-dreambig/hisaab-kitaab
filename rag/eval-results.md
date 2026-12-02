# KPRA RAG - Retrieval Evaluation

Top-5 retrieval, current law by default. Verdicts: correct = expected section/doc in the top chunk (or expected doc + keyword in top chunk); partial = expected doc or keyword in the top 5 but not top; wrong = neither in the top 5. This measures retrieval, not final wording.

## Tally: {'correct': 25}  (n=25)

Current-law questions (n=25): top-1 correct 25, top-5 recall 25.

Corpus-gap questions (n=0): no current-law source exists in the corpus for these (2024 Withholding Regulation missing); they are scored with past law included and tallied separately.

### Q01 [registration] - correct (top-5 recall: True)

Q: I run a software house in Peshawar, do I need KPRA registration as well as FBR registration?

Expected: KPSTSA-2022-2026 s.30

Top chunk: KPSTSA-2022-2026 First Schedule items 32-33 (p. 63, score 0.2952)

Top 5: KPSTSA-2022-2026 First Schedule items 32-33; KPSTSA-2022-2026 First Schedule; KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 Second Schedule; KP-STS-Regulations-2024 s.125 Registration

### Q02 [registration] - correct (top-5 recall: True)

Q: I provide services from Peshawar to a client in Lahore, KPRA or PRA?

Expected: KPSTSA-2022-2026 s.4

Top chunk: KPSTSA-2022-2026 s.2 Definitions (part 9/14) (p. 2, score 0.128)

Top 5: KPSTSA-2022-2026 s.2 Definitions (part 9/14); KPSTSA-2022-2026 s.4 Application of principles of origin and reverse charge in certain situations; KP-STS-Regulations-2024 s.50 Registration; KPSTSA-2022-2026 s.3 Taxable service; KP-STS-Regulations-2024 s.51 Value of services

### Q03 [registration] - correct (top-5 recall: True)

Q: I am a freelancer and sole proprietor, is there a turnover threshold for KPRA registration?

Expected: KP-STS-Regulations-2024 registration

Top chunk: KP-STS-Regulations-2024 s.4 Requirement of registration (p. 2, score 0.2693)

Top 5: KP-STS-Regulations-2024 s.4 Requirement of registration; KPSTSA-2022-2026 s.29 Registration and application for registration (part 1/3); KP-STS-Regulations-2024 s.50 Registration; KP-STS-Regulations-2024 s.130 Registration; KP-STS-Regulations-2024 s.10 Sanctity of registration

### Q04 [registration] - correct (top-5 recall: True)

Q: My service is not listed in the Second Schedule, is it taxable at 15 percent?

Expected: KPSTSA-2022-2026 s.9

Top chunk: KPSTSA-2022-2026 Second Schedule items 4-6 (p. 70, score 0.2287)

Top 5: KPSTSA-2022-2026 Second Schedule items 4-6; KPSTSA-2022-2026 s.12 Power to amend the Second Schedule; KPSTSA-2022-2026 s.9 Scope of tax and allied matters; KPSTSA-2022-2026 Second Schedule; KP-Finance-Act-2025 Amendment of the Khyber Pakhtunkhwa Act No. XIX of 2022 (part 3/41)

### Q05 [registration] - correct (top-5 recall: True)

Q: I only export IT services and get paid in foreign exchange, are they exempt?

Expected: KPSTSA-2022-2026 First Schedule

Top chunk: KPSTSA-2022-2026 First Schedule (p. 89, score 0.1723)

Top 5: KPSTSA-2022-2026 First Schedule; KP-STS-Regulations-2024 s.64 Registration; KPSTSA-2022-2026 First Schedule items 32-33; KP-STS-Regulations-2024 s.33 Invoicing and record keeping (part 4/4); KP-STS-Regulations-2024 s.65 Value of services and payment of tax

### Q06 [rates] - correct (top-5 recall: True)

Q: What is the KPRA rate for a restaurant bill paid by card versus cash?

Expected: KPSTSA-2022-2026 Second Schedule

Top chunk: KPSTSA-2022-2026 Second Schedule (p. 70, score 0.3545)

Top 5: KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 s.9 Scope of tax and allied matters; KPSTSA-2022-2026 First Schedule items 3-4; KPSTSA-2022-2026 First Schedule

### Q07 [rates] - correct (top-5 recall: True)

Q: What rate should a construction contractor charge on a private project versus a government ADP project approved in 2026?

Expected: KPSTSA-2022-2026 Second Schedule

Top chunk: KPSTSA-2022-2026 Second Schedule (p. 70, score 0.3818)

Top 5: KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 s.9 Scope of tax and allied matters; KPSTSA-2022-2024 Second Schedule; KPSTSA-2022-2024 Second Schedule

### Q08 [rates] - correct (top-5 recall: True)

Q: What is the sales tax on a private hospital bill or lab test in 2026-27?

Expected: KPSTSA-2022-2026 Second Schedule

Top chunk: KPSTSA-2022-2026 Second Schedule (p. 99, score 0.314)

Top 5: KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 First Schedule; KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2024 Second Schedule; KPSTSA-2022-2024 First Schedule

### Q09 [rates] - correct (top-5 recall: True)

Q: I am a non-corporate beauty salon, is the rate 5 percent or 15 percent?

Expected: KPSTSA-2022-2026 Second Schedule

Top chunk: KP-STS-Regulations-2024 s.96 Payment of tax (p. 43, score 0.3488)

Top 5: KP-STS-Regulations-2024 s.96 Payment of tax; KP-STS-Regulations-2024 s.92 Applicability; KPSTSA-2022-2026 s.9 Scope of tax and allied matters; KP-STS-Regulations-2024 s.93 Registration; KPSTSA-2022-2026 Second Schedule items 3-4

### Q10 [rates] - correct (top-5 recall: True)

Q: What is the rate for renting out my shop of 400 square feet?

Expected: KPSTSA-2022-2026 Second Schedule

Top chunk: KPSTSA-2022-2026 Second Schedule (p. 70, score 0.3708)

Top 5: KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 Second Schedule; KPSTSA-2022-2026 First Schedule; KPSTSA-2022-2026 First Schedule items 32-33; KP-STS-Withholding-Reg-2024 s.9 Registration of withholding agents of different categories

### Q11 [invoicing] - correct (top-5 recall: True)

Q: Can I claim input tax if I charge the 5 percent IT services rate?

Expected: KPSTSA-2022-2026 s.18

Top chunk: KPSTSA-2022-2026 s.17 Input tax credit not allowed (part 3/4) (p. 16, score 0.2438)

Top 5: KPSTSA-2022-2026 s.17 Input tax credit not allowed (part 3/4); KP-STS-Withholding-Reg-2024 s.7 Input tax adjustment under the withholding regime; KPSTSA-2022-2026 s.9 Scope of tax and allied matters; KPSTSA-2022-2026 s.17 Input tax credit not allowed (part 4/4); KP-STS-Regulations-2024 s.24 Input tax credit not allowed

### Q12 [invoicing] - correct (top-5 recall: True)

Q: How do I file a KPRA monthly return, and what are the 15th and 18th deadlines?

Expected: KPSTSA-2022-2026 s.21

Top chunk: KP-STS-Regulations-2024 s.127 Payment of tax and filing of return (p. 49, score 0.1303)

Top 5: KP-STS-Regulations-2024 s.127 Payment of tax and filing of return; KP-STS-Regulations-2024 s.17 Time and manner of submission of Annex-C of the return; KP-STS-Regulations-2024 s.132 Payment of tax and filing of return; KP-STS-Regulations-2024 s.18 Time and manner of payment of tax and filing of electronic return; KP-STS-Regulations-2024 s.182 Payment of tax and filing of return

### Q13 [invoicing] - correct (top-5 recall: True)

Q: How do I file a nil return and can I revise a submitted return?

Expected: KPSTSA-2022-2026 s.21

Top chunk: KP-STS-Regulations-2024 s.182 Payment of tax and filing of return (p. 64, score 0.1543)

Top 5: KP-STS-Regulations-2024 s.182 Payment of tax and filing of return; KP-STS-Regulations-2024 s.17 Time and manner of submission of Annex-C of the return; KP-STS-Regulations-2024 s.127 Payment of tax and filing of return; KP-STS-Regulations-2024 s.18 Time and manner of payment of tax and filing of electronic return; KP-STS-Regulations-2024 s.132 Payment of tax and filing of return

### Q14 [invoicing] - correct (top-5 recall: True)

Q: What must be on a KPRA tax invoice, do I need RIMS or a QR code?

Expected: KPSTSA-2022-2026 s.34

Top chunk: KP-STS-Regulations-2024 s.85 Invoicing (p. 39, score 0.1792)

Top 5: KP-STS-Regulations-2024 s.85 Invoicing; KPSTSA-2022-2026 Second Schedule; KP-Finance-Act-2025 Amendment of the Khyber Pakhtunkhwa Act No. XIX of 2022 (part 6/41); KP-STS-Regulations-2024 s.116 Book keeping and invoicing; KP-STS-Regulations-2024 s.205 Readjustment of invoice-format

### Q15 [invoicing] - correct (top-5 recall: True)

Q: I missed the return deadline by 5 days, what is the penalty?

Expected: KPSTSA-2022-2026 s.53

Top chunk: KPSTSA-2022-2026 s.53 Offences and penalties (part 1/18) (p. 33, score 0.1503)

Top 5: KPSTSA-2022-2026 s.53 Offences and penalties (part 1/18); KP-STS-Regulations-2024 s.17 Time and manner of submission of Annex-C of the return; KPSTSA-2022-2026 s.53 Offences and penalties (part 10/18); KPSTSA-2022-2026 s.39 Return; KPSTSA-2022-2026 s.37 Audit proceedings (part 3/3)

### Q16 [withholding] - correct (top-5 recall: True)

Q: I am a government department paying a consultant, how much KPRA tax do I withhold?

Expected: KPSTSA-2022-2026 s.14

Top chunk: KP-STS-Withholding-Reg-2024 s.6 Extent of withholding in other cases (p. 4, score 0.3776)

Top 5: KP-STS-Withholding-Reg-2024 s.6 Extent of withholding in other cases; KP-STS-Withholding-Reg-2024 s.14 Adjudication for failure or default in tax withholding; KPSTSA-2022-2026 s.14 Special procedure and tax withholding provisions; KP-STS-Withholding-Reg-2024 s.5 Compulsory application of full withholding; KP-STS-Withholding-Reg-2024 s.7 Input tax adjustment under the withholding regime

### Q17 [withholding] - correct (top-5 recall: True)

Q: My supplier is unregistered, do I withhold 50 percent or 100 percent?

Expected: KPSTSA-2022-2026 s.14

Top chunk: KP-STS-Withholding-Reg-2024 s.12 Conditions for withholding from unregistered service providers (p. 8, score 0.4399)

Top 5: KP-STS-Withholding-Reg-2024 s.12 Conditions for withholding from unregistered service providers; KP-STS-Withholding-Reg-2024 s.6 Extent of withholding in other cases; KP-STS-Withholding-Reg-2024 s.9 Registration of withholding agents of different categories; KP-STS-Withholding-Reg-2024 s.13 Issuance of withholding certificates; KP-STS-Withholding-Reg-2024 s.5 Compulsory application of full withholding

### Q18 [withholding] - correct (top-5 recall: True)

Q: Is withholding applicable on telecom, banking or courier services?

Expected: KP-STS-Withholding-Reg-2024 s.4

Top chunk: KP-STS-Withholding-Reg-2024 s.4 Services not subject to withholding (p. 4, score 0.9277)

Top 5: KP-STS-Withholding-Reg-2024 s.4 Services not subject to withholding; KP-STS-Withholding-Reg-2024 s.6 Extent of withholding in other cases; KP-STS-Withholding-Reg-2024 s.3 Withholding agents and their responsibility (part 1/4); KP-STS-Withholding-Reg-2024 s.9 Registration of withholding agents of different categories; KP-STS-Withholding-Reg-2024 s.5 Compulsory application of full withholding

### Q19 [withholding] - correct (top-5 recall: True)

Q: Where do I deposit withheld KPRA tax, and under what head?

Expected: KP-STS-Withholding-Reg-2024 s.10

Top chunk: KP-STS-Withholding-Reg-2024 s.10 Procedure for accounting and deposit of withheld amount of sales tax on services under different accounting systems of the Federal and Provincial Government (part 1/6) (p. 6, score 0.2477)

Top 5: KP-STS-Withholding-Reg-2024 s.10 Procedure for accounting and deposit of withheld amount of sales tax on services under different accounting systems of the Federal and Provincial Government (part 1/6); KP-STS-Withholding-Reg-2024 s.10 Procedure for accounting and deposit of withheld amount of sales tax on services under different accounting systems of the Federal and Provincial Government (part 6/6); KP-STS-Withholding-Reg-2024 s.8 Deposit time of withheld tax amounts; KP-STS-Regulations-2024 s.30 Filing of return and deposit of sales tax; KP-STS-Regulations-2024 s.90 Payment of tax

### Q20 [audit] - correct (top-5 recall: True)

Q: KPRA sent me a show-cause or audit notice, what do I do first and what records do I need?

Expected: KP-STS-Regulations-2024 s.138

Top chunk: KP-STS-Regulations-2024 s.149 Special Audit (p. 57, score 0.3149)

Top 5: KP-STS-Regulations-2024 s.149 Special Audit; KP-STS-Regulations-2024 s.150 Scope of special audit; KP-STS-Regulations-2024 s.148 Application; KP-STS-Regulations-2024 s.151 Form of audit report; KP-STS-Regulations-2024 s.134 Variety of sales tax audit

### Q21 [audit] - correct (top-5 recall: True)

Q: What is the default surcharge if I pay 3 months late on Rs 100,000?

Expected: KPSTSA-2022-2026 s.54

Top chunk: KPSTSA-2022-2026 s.55 Exemption from penalty and default surcharge (p. 46, score 0.3278)

Top 5: KPSTSA-2022-2026 s.55 Exemption from penalty and default surcharge; KPSTSA-2022-2026 s.54 Default surcharge; KPSTSA-2022-2026 s.37 Audit proceedings (part 3/3); KP-STS-Withholding-Reg-2024 s.14 Adjudication for failure or default in tax withholding; KP-Finance-Act-2025 Amendment of the Khyber Pakhtunkhwa Act No. 1 of 2024 (part 16/19)

### Q22 [appeals] - correct (top-5 recall: True)

Q: How do I appeal an assessment of Rs 3 million versus Rs 8 million, Collector Appeals or Tribunal, and within how many days?

Expected: KPSTSA-2022-2026 s.66

Top chunk: KP-STS-Regulations-2024 s.165 Appeal to Collector (Appeals) (p. 60, score 0.4777)

Top 5: KP-STS-Regulations-2024 s.165 Appeal to Collector (Appeals); KP-STS-Regulations-2024 s.174 Seal of the Collector (Appeals); KP-STS-Regulations-2024 s.176 Appeal to the Appellate Tribunal; KPSTSA-2022-2026 s.69 Appeal to the Appellate Tribunal; KPSTSA-2022-2026 s.70 Disposal of appeals by the Appellate Tribunal

### Q23 [appeals] - correct (top-5 recall: True)

Q: Can I get a stay of recovery while my appeal is pending?

Expected: KPSTSA-2022-2026 s.72

Top chunk: KPSTSA-2022-2026 s.72 Deposit of the tax demand while appeal is pending (p. 55, score 0.574)

Top 5: KPSTSA-2022-2026 s.72 Deposit of the tax demand while appeal is pending; KP-STS-Regulations-2024 s.165 Appeal to Collector (Appeals); KPSTSA-2022-2026 s.70 Disposal of appeals by the Appellate Tribunal; KPSTSA-2022-2026 s.67 Procedure in appeal; KP-STS-Regulations-2024 s.176 Appeal to the Appellate Tribunal

### Q24 [cross-province] - correct (top-5 recall: True)

Q: My client is in Sindh but my office is in KP, which authority taxes the service and will I be double taxed?

Expected: KPSTSA-2022-2026 s.4

Top chunk: KPSTSA-2022-2026 s.4 Application of principles of origin and reverse charge in certain situations (p. 10, score 0.1404)

Top 5: KPSTSA-2022-2026 s.4 Application of principles of origin and reverse charge in certain situations; KPSTSA-2022-2026 s.3 Taxable service; KP-STS-Regulations-2024 s.50 Registration; KPSTSA-2022-2026 s.2 Definitions (part 9/14); KPSTSA-2022-2026 s.29 Registration and application for registration (part 1/3)

### Q25 [change-of-law] - correct (top-5 recall: True)

Q: The rate for my service changed in May and July 2026, which rate applies to a service supplied in June 2026?

Expected: KPSTSA-2022-2026 Second Schedule

Top chunk: KPSTSA-2022-2026 s.13 Effect of change in the rate of tax (p. 14, score 0.1997)

Top 5: KPSTSA-2022-2026 s.13 Effect of change in the rate of tax; KP-STS-Regulations-2024 s.119 Rate of tax; KPSTSA-2022-2026 s.2 Definitions (part 14/14); KPSTSA-2022-2024 s.13 Effect of change in the rate of tax; KPSTSA-2022-2026 s.9 Scope of tax and allied matters
