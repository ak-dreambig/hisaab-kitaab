# KPRA Second Schedule rate table - verification

Every row in `rate_table.json` is verified below against the exact wording in the consolidated Act PDF,
`KPSTSA-2022-Updated-Finance-act-2026 (1).pdf` (clean-corpus), Second Schedule Part I / Part II, PDF pages 70-88,
plus s.9 on PDF page 13 for the standard rate. Cross-checks against the May 2026 Gazette amendments PDF
(`kpsts-act-2022-amendments-first-second-schedules-may-2026-readable.pdf`) are noted where they apply.
No rate, condition or item number in the table was guessed. Anything that could not be verified word-for-word
is in the UNVERIFIED list at the end and is NOT in `rate_table.json`.

## Verified rows (85)

### 1. Item s.9 - 15% - p.13

Service: Standard rate (all taxable services not in the Second Schedule)

Condition: Applies to every taxable service not listed in the Second Schedule at a different rate; also applies where a schedule entry expressly says corporate entities or a named case pays the standard rate.

Input tax adjustable: True | Effective from: 2026-07-01

Source: KP Sales Tax on Services Act 2022, s.9, as in force 1 July 2026

> Quoted from the PDF: "there shall be charged, levied, collected and paid a tax at the rate of fifteen per cent on the value of a taxable service, which shall be deemed and treated as the standard or general rate of tax for all purposes of this Act: Provided that the rate of tax on the services or class of services listed in the Second Schedule shall be the rate as specified against such services subject to the conditions mentioned therein, if any;"

### 2. Item 1 - 19.5% - p.70

Service: Telecommunication and similar, allied or ancillary services (telephone, messaging, bandwidth, internet, broadband, DCNS, LDI, cable TV / IPTV via ISP, vehicle tracking and alarm services, and all other similar services)

Condition: All telecommunication and similar, allied or ancillary services listed in Part I serial 1(a)-(n). Incoming international calls: charges received by telecom providers abroad are taxed on tax-fraction basis only to the extent shared or received by domestic providers, treating the shared/received charges as tax-inclusive.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part I serial 1

> Quoted from the PDF: "Nineteen and a half Percent (19.5%)"

### 3. Item 2(i) - 5% - p.71

Service: Non-corporate hostels and messes (whole range of services including accommodation, food supplies and laundry)

Condition: Provided by non-corporate hostels and messes. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(i)

> Quoted from the PDF: "(i) Five Percent (5%) without any input tax adjustment."

### 4. Item 2(ii) - 10% - p.71

Service: Non-corporate stand-alone restaurants, hotels or chains of such hotels (guest houses, lodges, motels, resorts, farm-houses, motorway/highway-side accommodation, restaurants including food supply chains, ice cream parlors)

Condition: Non-corporate providers. Rate is 10% except where payment is received through debit/credit/prepaid card, mobile wallet, QR scanning or online banking payment (see serial 2 digital-payment row, 6%). No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(ii)

> Quoted from the PDF: "(ii) Ten percent (10%) without input tax adjustment"

### 5. Item 2(ii)/(iii) - 6% - p.71

Service: Restaurant and hotel services, and club services, where payment is received digitally

Condition: Payment against restaurant and hotel services received through debit, credit or prepaid cards, mobile wallets or QR scanning, including online payments through banking channel in the declared business bank accounts. No input tax adjustment or refund admissible. Clarification I extends the same 6% rate to corporate sector entities providing services throughout the provinces on the same payment condition; where payment is received in cash, the applicable rate is the standard rate of tax.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 2(iii) proviso

> Quoted from the PDF: "Provided that for clause (ii) & (iii) Six Percent (06%) rate shall be applicable where payment against restaurant and hotel services is received through debit, credit or prepaid cards, mobile wallets or QR scanning including online payments through banking channel in the declared business bank accounts subject to the condition that no input tax adjustment or refund shall be admissible."

### 6. Item 2(iv) - 2% - p.72

Service: Traditional non-corporate restaurants (Dhaba, hut-type or road/street-side non-air-conditioned restaurants serving limited pre-cooked food, informal seating) and traditional accommodation (sarrayae, inns, open-air overnight beds near railway/bus/wagon stands, charges not exceeding Rs 300 per bed)

Condition: Non-corporate entities; overnight stay charges do not exceed Rs 300 per bed. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(iv)

> Quoted from the PDF: "(iv) Two percent (02%) without input tax adjustment"

### 7. Item 2(v) Cat A - Rs 50000 (fixed_pkr_per_function) - p.72

Service: Wedding / marriage / shadi halls, Category A (capacity 500 or above persons, located in posh area of a major city)

Condition: Fixed tax per function, only where the hall opts for the fixed-tax option and intimates the respective tax jurisdiction before charging fixed tax. Halls not availing the fixed-tax option charge the standard rate on total value of services. A hall on fixed tax shall not revert to standard rate without approval of the Management Committee.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(v)

> Quoted from the PDF: "Category A: Rs. 50,000 per Function"

### 8. Item 2(v) Cat B - Rs 20000 (fixed_pkr_per_function) - p.72

Service: Wedding / marriage / shadi halls, Category B (capacity more than 300 but less than 500 persons, located in municipality)

Condition: Fixed tax per function, only where the hall opts for the fixed-tax option and intimates the respective tax jurisdiction before charging fixed tax. Halls not availing the fixed-tax option charge the standard rate on total value of services.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(v)

> Quoted from the PDF: "Category B: Rs. 20,000 per Function, and"

### 9. Item 2(v) Cat C - Rs 10000 (fixed_pkr_per_function) - p.72

Service: Wedding / marriage / shadi halls, Category C (capacity less than 300 persons, located in suburb or roadside outside main city)

Condition: Fixed tax per function, only where the hall opts for the fixed-tax option and intimates the respective tax jurisdiction before charging fixed tax. Halls not availing the fixed-tax option charge the standard rate on total value of services.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(v)

> Quoted from the PDF: "Category C: Rs. 10,000 per Function."

### 10. Item 2(v) - 15% - p.73

Service: Wedding / marriage / shadi halls, marques or lawns not availing the fixed-tax option

Condition: Standard rate of tax on the total value of services, where the hall does not opt for the fixed per-function tax.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2, Clarification III

> Quoted from the PDF: "Wedding halls/Marriage/Shadi Halls/marques/lawns not availing fixed tax option shall charge standard rate of tax on the total value of services."

### 11. Item 2(vi) - 5% - p.72

Service: Caterers (stand-alone or otherwise), food provisioning / food servicing / food supply facilities, suppliers of prepared eatables and drinkables, pandals and shamianas

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(vi)

> Quoted from the PDF: "(vi) Five percent (5%) without input tax adjustment."

### 12. Item 2(vii) - 10% - p.72

Service: Non-corporate hospitality businesses (hotels, guest houses, rest houses, lodges, restaurants and similar accommodation and food serving businesses)

Condition: Non-corporate sector hospitality businesses. No input tax adjustment. (The 6% digital-payment rate in the serial 2 digital-payment row applies where payment is received through card, mobile wallet, QR or online banking payment.)

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 2(vii)

> Quoted from the PDF: "(vii) Ten percent (10%) without input tax adjustment,"

### 13. Item 3 - 2% - p.74

Service: Private sector health care centres (all health-related services: consultation fee, admission fee, hospitalisation charges bed/room, diagnostic and pathological services, medical procedures, surgical services, nursing care, physiotherapy, rehabilitation and any ancillary or allied medical services)

Condition: Private sector health care centres. No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 3

> Quoted from the PDF: "[Two percent (02%), without any input tax adjustment, shall be charged on all health-related services, including but not limited to consultation fee, admission fee, hospitalization charges (bed/room), diagnostic and pathological services, medical procedures, surgical services, nursing care, physiotherapy, rehabilitation, and any ancillary or allied medical services.]"

### 14. Item 4 - 5% - p.74

Service: Beauty parlors, beauty clinics, health care centres, cosmetic or plastic surgery centres/clinics, hair transplant centres/clinics, health clubs, gyms (including yoga), physical fitness centres, massage centres, pedicure/manicure centres, swimming pools and similar establishments, including hair dressing, hair colouring/dying and barber services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 4

> Quoted from the PDF: "Five percent (5%) without any input tax adjustment."

### 15. Item 5 - 2% - p.75

Service: Medium sized stand-alone or other launderers and dry cleaners, including carpet, sofa set or similar furniture cleaners/washers

Condition: Stand-alone / medium sized launderers and dry cleaners. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 5

> Quoted from the PDF: "Two percent (2%) without any input tax adjustment."

### 16. Item 5 - 15% - p.75

Service: Laundries and dry-cleaning or similar businesses operating under a chain-business system (with or without a brand name) or as part of a hotel or other accommodation business

Condition: Standard rate of tax applies to chain-system laundries/dry cleaners and those operating as part of hotel/accommodation businesses.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 5, proviso

> Quoted from the PDF: "Provided that laundries and dry-cleaning or other similar businesses operating under chain-business-system with or without any business brand name or operating as a part of businesses providing hotel or other accommodation services and in all such cases, the rate of tax shall be standard rate of tax."

### 17. Item 6(a) - 8% - p.75

Service: Services by non-corporate entities not registered with SECP acting on behalf of others: customs agents, shipping agents (incl. import/export cargo freight forwarders), stock brokers, share transfer agents, business support or business/asset management agents, tour operators, travel agents, recruiting/recruitment agents, labour or manpower supply services, insurance agents, commission agents, distribution agents incl. wholesale trade on commission, and similar commission-based business transaction work

Condition: Non-corporate entities not registered with SECP. Tax is payable to the Authority in all cases where clients/customers/buyers are located in the Province, regardless of where the person's business or office is. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 6(a)

> Quoted from the PDF: "Eight percent (8%) without any input tax adjustment."

### 18. Item 6(b) - 5% - p.75

Service: Business support services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 6(b)

> Quoted from the PDF: "Five percent (5%) without any input tax adjustment."

### 19. Item 6(c) - Rs 3000 (fixed_pkr_per_goods_declaration) - p.75

Service: Customs Agent services

Condition: Fixed rate per Goods Declaration.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 6(c)

> Quoted from the PDF: "Fixed Rate of Rupees 3,000/- per Goods Declaration."

### 20. Item 6(d)(i) - Rs 5000 (fixed_pkr_per_person) - p.75

Service: Travel agent services for arrangement of Umrah

Condition: Fixed rate for each person between age 13 and 60 years.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 6(d)(i)

> Quoted from the PDF: "Rs 5000 for each person between age 13 and 60 years;"

### 21. Item 6(d)(ii) - Rs 10000 (fixed_pkr_per_person) - p.75

Service: Travel agent services for arrangement of Hajj

Condition: Fixed rate for each person between age 13 and 60 years.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 6(d)(ii)

> Quoted from the PDF: "Rs 10000 for each person between age 13 and 60 years."

### 22. Item 6 - 15% - p.76

Service: Services under serial 6 provided by corporate entities

Condition: All corporate entities providing services under this entry charge tax at the standard rate.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 6, Explanation-III

> Quoted from the PDF: "Explanation-III: All corporate entities, providing services under this entry shall charge tax at standard rate."

### 23. Item 7(a) - 10% - p.76

Service: Advertisements on TV (incl. cable TV), radio, CCTV, newspapers, periodicals, magazines and similar publications, websites and internet, poles, bill boards, electronic bill boards, hoarding boards, signboards and similar media; lease/renting of space for displaying advertisements; other advertisement services incl. advertising agents

Condition: No input tax adjustment. Where space is rented/leased for advertisement by Government or public/parapublic sector authorities, the whole tax due is withheld/deducted and paid directly by that authority. Where advertisements are relayed/telecast/circulated in more than one province, tax is paid to the Authority on apportionment by population ratio of Khyber Pakhtunkhwa.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 7(a)

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment."

### 24. Item 7(b) - 2% - p.76

Service: Advertisements on or through print media of all types and forms

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 7(b)

> Quoted from the PDF: "Two percent (2%) without any input tax adjustment."

### 25. Item 8 - 2% - p.76

Service: Non-corporate entities in sale, purchase, rent or hire (other than rent-a-car): property dealers/agents/realtors; car and other automobile dealers (old or new); dealers of electrical/electronic equipment, appliances; dealers of plant and machinery incl. construction machinery and capital goods; dealers of other second-hand goods; renting services for plant, machinery incl. construction machinery and other equipment

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 8

> Quoted from the PDF: "Two percent (2%) without any input tax adjustment."

### 26. Item 8 - 15% - p.76

Service: Services under serial 8 provided by corporate entities

Condition: Services under this entry provided by corporate entities remain taxable at the standard rate of tax.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 8, Explanation

> Quoted from the PDF: "Explanation: For the purpose of clarity, the services falling under this entry which are provided by corporate entities shall remain taxable at standard rate of tax"

### 27. Item 9(a) - 5% - p.77

Service: Non-corporate specialised workshops: auto-workshops; industrial/construction/earth-moving/heavy-duty machinery workshops; heavy/light electric, electrical or electronic machinery workshops (transformers, generators, turbines, motors, pumps, computer hardware etc.); aircraft/helicopter repair or maintenance; car washing incl. compounding/polishing and service stations; other workshops; bus station services

Condition: Non-corporate specialised workshops. No input tax adjustment. Sub-clause (vii) bus station services added by Gazette Notification 13 May 2026.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 9(a)

> Quoted from the PDF: "Five percent (5%) without any input tax adjustment."

### 28. Item 9(b) - 2% - p.77

Service: Stand-alone car wash (car wash station) services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 9(b)

> Quoted from the PDF: "Two percent (2%) without any input tax adjustment."

### 29. Item 9(c) - 10% - p.77

Service: Authorised automobile dealers' workshops (whole range of workshop services including car wash)

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 9(c)

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment."

### 30. Item 9 - 15% - p.77

Service: Services under serial 9 provided by corporate entities

Condition: Services under this entry provided by corporate entities remain taxable at the standard rate of tax.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 9, Explanation

> Quoted from the PDF: "Explanation: For the purpose of clarity, the services falling under this entry which are provided by corporate entities shall remain taxable at standard rate of tax."

### 31. Item 10(a)-(f) - 10% - p.77

Service: Non-corporate specialised agencies: security agencies (incl. cash/precious articles transport security, tracking, security alarm); credit rating agencies; project/business project planning or preparation agencies; market research/survey agencies; private detective or intelligence agencies; other similar agencies

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 10(a)-(f)

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment"

### 32. Item 10(g) - 5% - p.78

Service: Research and development services

Condition: No input tax adjustment. Clause (g) inserted by Gazette Notification 13 May 2026.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 10(g)

> Quoted from the PDF: "[Five percent (05%), without any input tax adjustment]"

### 33. Item 10 - 15% - p.78

Service: Services under serial 10 provided by corporate entities

Condition: Services under this entry provided by corporate entities remain taxable at the standard rate of tax.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 10, Explanation

> Quoted from the PDF: "Explanation: For the purpose of clarity, the services falling under this entry which are provided by corporate entities shall remain taxable at standard rate of tax."

### 34. Item 11(a) - 5% - p.78

Service: Construction services by construction contractors, architects, civil engineers, land/property surveyors, construction consultants, designing and supervision consultants, town/real estate/property promoters, developers or planners, interior decorators and allied professions (construction of structures, buildings, roads, bridges, underpasses, flyovers, civil works, electro-mechanical works, turn-key and EPC projects; allied works such as electrical, mechanical, gas fitting, plumbing, water boring, wood work, plastering, flooring, steel work, paint and finishing; landscaping and land development design)

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11(a)

> Quoted from the PDF: "Five percent (5%) without any input tax adjustment."

### 35. Item 11(b) - 4% - p.78

Service: Government funded construction projects, including ADP/PSDP-funded projects and construction of hydropower projects

Condition: Government funded project means any construction, erection, installation, development, rehabilitation, expansion, improvement, repair or maintenance project wholly or partly financed, funded, sponsored or supported through public funds, including ADP/PSDP funds, grants, loans or other public financing, or budgetary allocations of any Federal/Provincial Ministry, Division, Department, Authority, corporation or other public sector entity. The 4% rate is NOT applicable on ADP funded projects approved or initiated before 1 July 2025 (Clarification (v)). No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11(b) (definition of Government funded project inserted by Finance Act 2026)

> Quoted from the PDF: "Four percent (4%) without any input tax adjustment"

### 36. Item 11(c) - Rs 100 (fixed_pkr_per_sq_yard) - p.79

Service: Land development (specific fixed tax)

Condition: Rs 100 per square yard of the total (aggregate or gross) developed land, without any segregation, fragmentation, segmentation, splitting or slicing by factual or intended use. No input tax adjustment. Tax is not charged on areas allocated exclusively for schools, medical dispensaries, mosques, graveyards, parks, public toilets, corridors and stairs meant for common public use without commercial aspect (Clarification (iv)).

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11(c)

> Quoted from the PDF: "One hundred rupees (Rs.100 only) per square yard of the total (aggregate or gross) developed land without any segregation, fragmentation, segmentation, splitting or slicing with reference to the factual or intended use whether immediate or subsequent and no input tax adjustment shall be admissible in this regard."

### 37. Item 11(d) - Rs 50 (fixed_pkr_per_sq_ft) - p.79

Service: Commercial construction of residential buildings, flats or apartments, commercial plazas, malls, towers or complexes

Condition: Rs 50 per square foot of the covered area. No input tax adjustment. Tax is not charged on areas allocated exclusively for schools, medical dispensaries, mosques, graveyards, parks, public toilets, corridors and stairs meant for common public use without commercial aspect (Clarification (iv)).

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11(d)

> Quoted from the PDF: "Fifty Rupees (Rs.50 only) per square feet of the covered area without any input tax adjustment"

### 38. Item 11 Exemption (a) - 0% - p.79

Service: Construction work for development of industrial estates/zones, consular buildings, and construction works under international tenders based on and funded from foreign grants-in-aid agreements or arrangements

Condition: Full exemption from tax under serial 11. The exemption cannot be used to claim any refund, waiver, dispensation or relief of tax already deposited, paid or recovered on or before 30 June 2021.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11, Exemption (a)

> Quoted from the PDF: "Exemption: Full exemption on: (a) The construction work in respect of development of industrial estates/zones, consular buildings and construction works under international tenders based on and funded from foreign grants-in-aid agreements or arrangements."

### 39. Item 11 Exemption (b) - 0% - p.79

Service: Residential construction and allied works under the Prime Minister's Naya Pakistan Housing Scheme

Condition: Full exemption from tax under serial 11.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11, Exemption (b)

> Quoted from the PDF: "(b) Residential construction and allied works in respect of the Prime Minister's Naya Pakistan Housing Scheme."

### 40. Item 11 Exemption (c) - 0% - p.79

Service: Construction projects under the Government's Annual Development Programme (ADP) initiated, or completed, before 30 June 2021, or where payments (full or in part) were made on or before 30 June 2021 (ongoing projects with agreements/contracts signed before that date qualify regardless of payment schedule)

Condition: Full exemption from tax under serial 11. 'Initiated' means the date of actual signing of the agreements for Government sector construction projects. The exemption cannot be used to claim any refund, waiver, dispensation or relief of tax already deposited, paid or recovered on or before 30 June 2021.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11, Exemption (c)

> Quoted from the PDF: "(c) The projects initiated or under taken under Government's Annual Development Programme (ADP) provided either such projects have been initiated or complete donor before 30th June, 2021 or payments, whether full or in part, in respect thereof have been made on or before the said date (the ongoing projects in respect of which agreements or contracts were signed before the said date, shall been titled to this exemption regardless of the schedule of payments relating thereto)."

### 41. Item 11 Exemption (d) - 0% - p.80

Service: Construction work of Public Sector Development Programme (PSDP) projects, to the extent of the portion or portions undertaken and completed before 30 June 2021

Condition: Full exemption only for the portion(s) completed before 30 June 2021, regardless of approval or initiation dates. No exemption on any portion not completed before 30 June 2021.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11, Exemption (d)

> Quoted from the PDF: "(d) To the extent of such portion or portions of the construction work of the projects of Public Sector Development Programme (PSDP), as were undertaken and completed before 30th June, 2021, regardless of the dates of their approval or initiation; provided that no such exemption shall be claimed or available on such portion or portions of the work of such project or projects as has/have not been completed before 30th June, 2021."

### 42. Item 11 Exemption (e) - 0% - p.80

Service: Construction services, including allied works, for low-cost housing projects and schemes of the Provincial Housing Authority of Khyber Pakhtunkhwa

Condition: Full exemption from tax under serial 11.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 11, Exemption (e)

> Quoted from the PDF: "(e) Construction services, including allied works, provided or rendered in respect of low-cost housing projects and schemes of the Provincial Housing Authority of Khyber Pakhtunkhwa."

### 43. Item 12 - 5% - p.81

Service: Digital or IT-based services in whatever form or manner: web design and development; mobile app development; server management; page-speed and UX/UI optimisation; PPC marketing, blogging; Google AdWords, Facebook/Instagram advertising; custom software development, assessment and road map development, software maintenance and support, supply/sale of software; online digital marketing (SEO); social media, content, affiliate, influencer, email and viral marketing; IT/digital cloud-based content streaming, live streaming, OTT platforms, on-demand streaming, cross-platform accessibility, VOD libraries and similar subscription-based services; IT infrastructure and network management; IT design and development for applications, networks and systems; licensing the right to use computer software and databases; online contents

Condition: No input tax adjustment. Clauses (k) to (o) (IT infrastructure/network management, IT design and development, software licensing, online contents) added by Gazette Notification 13 May 2026.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 12

> Quoted from the PDF: "Five percent (05%) without any input tax adjustment."

### 44. Item 13 - 2% - p.81

Service: Leases (including re-leasing by lessees) and licences (including sub-contracting or licence usage permissions by licence holders) granted, and fees and royalties received, for exploration and production (E&P) or mining of minerals, oil and gas

Condition: Rate applies to the leases, licences, fees and royalties received by Government Departments or, as the case may be, by the lessees or licensees. Tax on a fee or royalty received by a government department or authority is paid on receipt basis directly by that department or authority. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 13

> Quoted from the PDF: "The rate of tax on the leases (including re-leasing by the lessees) and licenses (including sub-contracting or license usage permissions by license holder) granted or fees and royalties, received by Government Departments, or as the case may be, by the lessees or licensees, shall be Two percent (2%) without any input tax adjustment"

### 45. Item 13 - 15% - p.81

Service: Services relating to works or projects in respect of exploration and production (E&P) or mining of minerals, oil and gas, including licensing, renting or re-renting, leasing or re-leasing, surveys, geo-map development, equipment mobility, product evaluation, product marketing and other related or allied services (other than the lease/licence fees and royalties in the 2% row)

Condition: Chargeable at the standard rate of tax per the Clarification to serial 13.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 13, Clarification

> Quoted from the PDF: "Clarification: The Services relating to works or projects in respect of exploration and production (E&P) or mining of minerals and Oil & Gas including surveys, geo-map development, equipment mobility, product evaluation, product marketing and other services or activities related or allied thereto shall be chargeable at the standard rate of tax."

### 46. Item 14 - 10% - p.82

Service: Non-corporate airport services: passenger facilitation, car parking, cargo handling, cargo warehousing/storage, aviation support services, flight kitchen supplies, renting of special purpose machinery/equipment/vehicles, porterage, quarantine and fumigation/vaccination, janitorial services, aircraft cleansing, aircraft maintenance, jet or other fuel supply

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 14

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment"

### 47. Item 14 - 15% - p.82

Service: Airport services under serial 14 provided by corporate entities

Condition: Services under this entry provided by corporate entities remain taxable at the standard rate of tax.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 14, Explanation

> Quoted from the PDF: "Explanation: For the purpose of clarity, the services falling under this entry which are provided by corporate entities shall remain taxable at standard rate of tax."

### 48. Item 15 - 10% - p.82

Service: Non-corporate dry port services: operation of a dry port and services at or in respect of a dry port such as inward/outward transportation/movement of goods, cargo handling, cargo storage or warehousing, loading/unloading, booking or discharge of cargo, inspections, certification and similar cargo-related services

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 15

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment"

### 49. Item 15 - 15% - p.82

Service: Dry port services under serial 15 provided by corporate entities

Condition: Services under this entry provided by corporate entities remain taxable at the standard rate of tax.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 15, Explanation

> Quoted from the PDF: "Explanation: For the purpose of clarity, the services falling under this entry which are provided by corporate entities shall remain taxable at standard rate of tax."

### 50. Item 16(a) - 5% - p.82

Service: Practitioners, professionals, consultants and advisers in any field or discipline: medical, dental or allied health (incl. para-medics and specialised technicians); human resource management/development incl. training; veterinary and allied sciences incl. pet care; law and allied fields; financial, accountancy, cost accountancy, audit, tax management or tax affairs; business planning, management, reforms, communication incl. hospitality administration; software or IT-based system development or management; similar services in other fields

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 16(a)

> Quoted from the PDF: "Five percent (5%) without any input tax adjustment:"

### 51. Item 16(b) - 2% - p.82

Service: Practitioners, professionals, consultants or advisers of medical (including dental) professions or fields

Condition: No input tax adjustment. NOTE: clause (b) as printed also names legal professions or fields; clause (c) separately imposes a fixed Rs 500 per case on legal professionals at filing. See verification file, ambiguity note A2.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 16(b)

> Quoted from the PDF: "Two percent (2%) without any input tax adjustment."

### 52. Item 16(c) - Rs 500 (fixed_pkr_per_case) - p.82

Service: Practitioners, professionals, consultants or advisers of the legal profession or field

Condition: Fixed sales tax deposited at the time of filing of each case, appeal or petition; proof of payment is attached with the Power of Attorney. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 16(c)

> Quoted from the PDF: "Fixed Rate of Rupees 500/- per each case without any input tax adjustment"

### 53. Item 17 - 2% - p.83

Service: Cinematographic production, photographic services, recording services and telecasting/broadcasting services: film making/production incl. drama production in serials or otherwise; telecasting or broadcasting services (other than TV cable operators); videotape and recording services, sound recording services, TV/radio production house services; photographic services; other similar, allied, ancillary or auxiliary services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 17

> Quoted from the PDF: "Two percent (02%) without any input tax adjustment"

### 54. Item 18 - 10% - p.83

Service: Event management services by non-corporate entities (planning, budgeting, scheduling, site selection, permits, transportation and parking coordination, speakers/entertainers, decor, event security, catering, picturing, video filming, musical enjoyment and any other allied or connected task)

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 18

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment"

### 55. Item 18 - 15% - p.83

Service: Event management services under serial 18 provided by corporate entities

Condition: Services under this entry provided by corporate entities remain taxable at the standard rate of tax.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 18, Explanation

> Quoted from the PDF: "Explanation: For the purpose of clarity, the services falling under this entry which are provided by corporate entities shall remain taxable at standard rate of tax"

### 56. Item 19 - 5% - p.83

Service: Non-corporate exhibition, convention or carnival services and allied services, including renting of purpose-specific property or space for such events

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 19

> Quoted from the PDF: "Five percent (05%) without any input tax adjustment"

### 57. Item 20 - 5% - p.83

Service: Cable TV operators other than those providing internet-based TV services, whether composite, multiple, bundled or otherwise

Condition: Internet-based TV services are chargeable under telecommunication services (serial 1, 19.5%), not here. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 20

> Quoted from the PDF: "Five percent (05%) without any input tax adjustment"

### 58. Item 21 - 2% - p.83

Service: Call centres (by whatever name called) engaged in mediating business, trade or sale/purchase transactions between sellers and buyers, whether located inside or outside the country

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 21

> Quoted from the PDF: "Two percent (2%) without any input tax adjustment."

### 59. Item 22 - 10% - p.83

Service: Non-corporate storage and warehousing services, including public bonded warehouses, cold storages and yard services used for storage of empty or loaded containers on rental or charges basis, including cold storage services (including other forms of warehousing of agriculture produce), regardless of corporate or non-corporate status

Condition: Applies regardless of corporate or non-corporate status. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 22

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment"

### 60. Item 23 - 10% - p.83

Service: Container terminal services by non-corporate entities, including storage or warehousing of containers either imported or meant for export, including transshipment or transit

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 23

> Quoted from the PDF: "Ten percent (10%) without any input tax adjustment"

### 61. Item 24 - 5% - p.84

Service: Facilities for intra and inter-provincial, including intra and intercity, travel or transportation (including carriage) of persons by road (passenger transportation)

Condition: No input tax adjustment. Clarification: for inter-provincial transportation of persons by road, the value for sales tax purposes is reduced by 50% where such services originate or terminate in the province.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 24

> Quoted from the PDF: "Five percent (05%) without input tax adjustment"

### 62. Item 25 - 2% - p.84

Service: Private laboratories, scientific laboratories, mechanical laboratories, chemical laboratories, electrical or electronics laboratories, pathological laboratories, forensic laboratories, medical diagnostic laboratories, including technical services relating to X-rays, CT scan, MR Imaging (MRI), ultrasound, echo and other such laboratories

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 25

> Quoted from the PDF: "[Two percent (02%), without any input tax adjustment.]"

### 63. Item 26 - 5% - p.84

Service: Valuation or assessment services, including competency and eligibility testing services and services involving written tests with or without interviews for job or work recruitment or selection for any other purpose (valuation/assessment includes revaluation, reassessment or repetition thereof)

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 26

> Quoted from the PDF: "Five percent (5%) without any input tax adjustment"

### 64. Item 27(i) - 2% - p.84

Service: Pakistan Railways courier services in relation to speedy, fast, quick or urgent mail, parcel or cargo services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 27(i)

> Quoted from the PDF: "Two percent (02%) without any input tax adjustment"

### 65. Item 27(ii) - 2% - p.84

Service: Pakistan Railways services for inland carriage of goods against freight or carriage charges

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 27(ii)

> Quoted from the PDF: "Two percent (02%) without any input tax adjustment"

### 66. Item 28 - 2% - p.84

Service: Services by underwriters, including sponsorship services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 28

> Quoted from the PDF: "Two percent (02%) without any input tax adjustment"

### 67. Item 29 - 2% - p.84

Service: Services by indenters and similar intermediaries

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 29

> Quoted from the PDF: "Two percent (2%) without any input tax adjustment"

### 68. Item 30 - 2% - p.84

Service: Services by auctioneers

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 30

> Quoted from the PDF: "Two percent (02%) without any input tax adjustment"

### 69. Item 31 - 2% - p.84

Service: Non-corporate quality assurance, quality control, quality inspection (including pre-inspection), quality verification or certification, including verification or certification of quality or standards under the ISO regime

Condition: Non-corporate entities. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 31

> Quoted from the PDF: "Two percent (02%) without any input tax adjustment"

### 70. Item 32 - 5% - p.85

Service: Rent-a-car or rent-a-cab services

Condition: Tax is payable regardless of the category of vehicle or logistics used. NOTE: unlike most Part II entries, the schedule text for this serial does NOT say 'without any input tax adjustment', so input tax adjustment is not disallowed by the schedule text for this serial. See verification file, note A1.

Input tax adjustable: True | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 32

> Quoted from the PDF: "Five percent (5%)"

### 71. Item 33 - 5% - p.85

Service: Ride-hailing or ride-hail services like Uber, Careem, Biker and Lyft, regardless of the mode, manner or dynamics of the business system involved

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 33

> Quoted from the PDF: "Five percent (05%) without Input tax adjustment"

### 72. Item 34 - 5% - p.85

Service: Online Market Place (OMP) including online platform or portal services, including online booking and reservation services by whatever name called (other than ride-hailing or ride-hail services)

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 34

> Quoted from the PDF: "Five percent (05%) without any input tax adjustment"

### 73. Item 35 - 2% - p.85

Service: Non-corporate services relating to installation, erection, commissioning or other permanent structure-affixed/linked/tied placement (whether full or in part) of any industrial, mechanical or electrical plant, machinery or equipment (excluding installation of domestic equipment for residential use)

Condition: Non-corporate entities. New, reconditioned, repaired, overhauled or old status of the equipment, and any related work or process, does not affect the levy. No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 35

> Quoted from the PDF: "Two percent (02%) without any input tax adjustment"

### 74. Item 36 - 5% - p.85

Service: Apartment/flats maintenance fee or charges, including house management, real estate management services and rent collection

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 36

> Quoted from the PDF: "Five percent (05%) without any input tax adjustment"

### 75. Item 37 - 5% - p.86

Service: Parking, towing and valet services, provided either on a contractual basis or directly to customers

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2025-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025, Part II serial 37

> Quoted from the PDF: "Five percent (05%) without any input tax adjustment"

### 76. Item 38 - 3% - p.85

Service: Rental or leasing services involving own or leased property; real estate services involving own or leased property including rental or leasing services involving own or leased property; leasing or rental services concerning other goods; renting services in respect of meters installed to track consumption including electricity, gas and water

Condition: No input tax adjustment. NOTE: the description text in the printed schedule is repetitive/garbled (see verification file, note A3); the 3% rate is certain, the exact scope wording is as printed.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 38

> Quoted from the PDF: "Three percent (03%), without any input tax adjustment."

### 77. Item 39 - 5% - p.85

Service: Transport services via pipeline

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 39

> Quoted from the PDF: "Five percent (05%), without any input tax adjustment."

### 78. Item 40 - 3% - p.85

Service: Foreign exchange services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 40

> Quoted from the PDF: "Three percent (03%), without any input tax adjustment."

### 79. Item 41 - 3% - p.85

Service: Motor vehicle insurance services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 41

> Quoted from the PDF: "Three percent (03%), without any input tax adjustment."

### 80. Item 42 - 5% - p.85

Service: Licensing services for the right to use intellectual property and similar products

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 42

> Quoted from the PDF: "Five percent (05%), without any input tax adjustment."

### 81. Item 43 - 5% - p.86

Service: Publishing and reproduction services

Condition: No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-05-13

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Gazette Notification 13 May 2026, Part II serial 43

> Quoted from the PDF: "Five percent (05%), without any input tax adjustment."

### 82. Item 44 - 4% - p.86

Service: All projects, whether related to construction or otherwise, funded or budgeted through Annual Development Programme (ADP) schemes, approved after 1 July 2025

Condition: Applies to all ADP-funded/budgeted projects approved after 1 July 2025. Social welfare projects (poverty alleviation, women and child welfare, support for persons with disabilities, skill development and employment generation, food/ration/cash assistance to needy families, shelter homes for orphans, widows or the elderly) are exempt. No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Finance Act 2026 (assented 1 July 2026), Part II serial 44

> Quoted from the PDF: "Four percent (04%), without any input tax adjustment."

### 83. Item 44 - 2% - p.86

Service: ADP projects approved on or after 1 July 2021 but on or before 30 June 2025 (ongoing projects, including any subsequent revision, amendment, variation, escalation, supplementary work order, assignment of additional work or curtailment changing the contract value, cost or estimated cost)

Condition: 2% applies to ongoing ADP projects approved on/after 1 July 2021 but on/before 30 June 2025. The 2% does NOT apply where an upward adjustment has been made in the applicable Market Rate System (MRS), Schedule of Rates (SOR), Composite Schedule of Rates (CSR) or any other Government notified rate forming the basis of the original work order, contract or agreement (in that case the applicable rate is not stated in the text, see verification file, note A4). NOTE: the 2% clarification text does not itself repeat 'without any input tax adjustment'; the flag is set false because the 2% is a variation of the same reduced-rate provision whose main 4% rate states no input tax adjustment.

Input tax adjustable: False | Effective from: 2026-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Finance Act 2026 (assented 1 July 2026), Part II serial 44, Clarification-I

> Quoted from the PDF: "in case of ongoing projects as were approved on or after 1st July, 2021 but on or before 30th June, 2025, and any subsequent revision, amendment, variation, escalation, supplementary work order, assignment of additional work or curtailment of the original scope of work results in an increase or decrease in the contract value, cost or estimated cost, the sales tax on services shall be charged, collected and paid at the rate of two percent."

### 84. Item 44 - 0% - p.86

Service: Social welfare projects funded/budgeted through ADP schemes (specifically designed or intended for poverty alleviation, women and child welfare, support for persons with disabilities, skill development and employment generation, distribution of food, ration or cash assistance to needy families, and establishment or operation of shelter homes for orphans, widows or the elderly)

Condition: Exempted from the levy and application of any tax.

Input tax adjustable: False | Effective from: 2026-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Finance Act 2026 (assented 1 July 2026), Part II serial 44, proviso

> Quoted from the PDF: "Provided that social welfare projects which are specifically designed or intended for poverty alleviation, women and child welfare, support for persons with disabilities, skill development and employment generation, distribution of food, ration or cash assistance to needy families and establishment or operation of shelter homes for orphans, widows or the elderly, shall be exempted from the levy and application of an tax."

### 85. Item 45 - 5% - p.86

Service: Services provided or rendered by any person, whether resident or non-resident, through a digital, electronic or online platform, exchange, application or interface, which enables, facilitates, intermediates or executes the buying, selling, exchange, forecasting, transfer or trading of virtual assets, digital assets, financial instruments, commodities, securities, derivatives or any other tradable instruments between two or more persons, for a consideration in the form of fee, commission, spread, markup or any other charge (including access to trading platforms, order matching, trade execution, clearing/settlement facilitation, wallet or account interfaces, custodial or non-custodial holding interfaces and ancillary services)

Condition: Classification is determined by economic substance and function, irrespective of nomenclature or legal form. 'Virtual asset' and 'virtual asset services' have the same meaning as under the Virtual Assets Act, 2026 or as defined by the Management Committee. No input tax adjustment.

Input tax adjustable: False | Effective from: 2026-07-01

Source: KP Sales Tax on Services Act 2022, Second Schedule, as substituted by Finance Act 2025 and amended by Finance Act 2026 (assented 1 July 2026), Part II serial 45

> Quoted from the PDF: "Five percent (05%), without any input tax adjustment."

## Serial coverage

Part I: serial 1 (telecom, 19.5%) - covered.
Part II: serials 2-45 - every serial has at least one row. Serial 1-45 coverage is complete:
2(i),(ii),(ii)/(iii) digital,(iv),(v) Cat A/B/C + standard option,(vi),(vii); 3; 4; 5 + chain standard;
6(a),(b),(c),(d)(i),(d)(ii) + corporate standard; 7(a),(b); 8 + corporate standard; 9(a),(b),(c) + corporate standard;
10(a)-(f),(g) + corporate standard; 11(a),(b),(c),(d) + Exemptions (a)-(e); 12; 13 (2% leases/fees/royalties + standard for other E&P services);
14 + corporate standard; 15 + corporate standard; 16(a),(b),(c); 17; 18 + corporate standard; 19; 20; 21; 22; 23; 24; 25; 26;
27(i),(ii); 28; 29; 30; 31; 32; 33; 34; 35; 36; 37; 38; 39; 40; 41; 42; 43; 44 (4%, 2%, social-welfare exemption); 45.
No serial 1-45 is missing a row.

## Conflicts: May 2026 amendments vs consolidated Act pages 70-98

No conflicts. The consolidated Act already incorporates the May 2026 Gazette Notification (13 May 2026) AND the
Finance Act 2026 (assented 1 July 2026). Every May 2026 change was found in place on pages 70-98, confirmed by the
footnotes printed in the consolidated PDF:

- Serial 2(iii) 6% digital-payment proviso: footnote 64, 'Substituted through Gazette Notification dated 13th May 2026 for the words "Ten percent (10%) without input tax adjustment:"'. The May 2026 amendments PDF says the same (Part II, item (a)).
- Serial 3, 2% on all health-related services: footnote 65, substituted 13 May 2026 for the old 5% rule with the Rs 10,000/day/bed condition. May 2026 amendments PDF item (b) matches.
- Serial 9(a)(vii) bus station services: footnote 66, 'Sub-clause Inserted through Gazette Notification dated 13th May 2026'. May 2026 amendments PDF item (c) matches.
- Serial 10(g) research and development services, 5%: footnotes 67 and 68, inserted 13 May 2026. May 2026 amendments PDF items (d) and (e) match.
- Serial 12 clauses (k)-(o): footnote 70, inserted 13 May 2026. May 2026 amendments PDF item (f) matches.
- Serial 25, 2%: footnote 71, substituted 13 May 2026 for the old 5%. May 2026 amendments PDF item (g) matches.
- Serials 38-44: footnote 73, 'Serial No. 38 to 44 inserted through Gazette Notification dated 13th May 2026'. May 2026 amendments PDF item (h) matches (rental/leasing 3%, pipeline 5%, foreign exchange 3%, motor vehicle insurance 3%, IP licensing 5%, publishing 5%, ADP projects 4%).
- Serial 44 was then SUBSTITUTED by Finance Act 2026 (footnote 72, assented 1 July 2026), adding Clarification-I (2% for projects approved 1 July 2021-30 June 2025) and Clarification-II (2% does not apply where MRS/SOR/CSR upward adjustment). The May 2026 version of serial 44 (4% + social-welfare exemption only) is superseded by this Finance Act 2026 text. The table uses the Finance Act 2026 version. This is a later amendment, not a conflict.
- Serial 45 (online trading / virtual assets, 5%): footnote 74, 'Inserted through Finance Act, 2026 (assented on: 1st July 2026)'. Not in the May 2026 amendments; it is a Finance Act 2026 addition, present on pages 86-87.
- Serial 11(b) definition of 'Government funded project': footnote 69, 'Inserted through Finance Act, 2026 (assented on: 1st July 2026)'.
- The older S# format schedule on PDF pages 99-117 was NOT used, as instructed; it is superseded.
- The First Schedule changes in the May 2026 amendments PDF (exemption conditions for serials 2, 26, 40, 33, 34) are First Schedule exemptions, not Second Schedule rates, and are not part of this table.

## Ambiguities flagged (rows ARE in the table; the flag is about an inference or a wording gap)

### A1. Serial 32 rent-a-car, input tax adjustment
The rate block for serial 32 reads only 'Five percent (5%)' (PDF p.85, confirmed in the block-level column dump).
It is the only Part II serial in the table whose rate text does NOT say 'without any input tax adjustment'
(serial 1 telecom, Part I, is the other one). The table therefore records input_tax_adjustable=true for serial 32,
i.e. the schedule text does not disallow input tax adjustment for rent-a-car. This is an absence-of-prohibition
reading, not an express statement; if the Authority has ruled otherwise, this flag is the place to correct it.

### A2. Serial 16(b) vs 16(c): legal profession
Clause (b) as printed covers 'practitioners, professionals, consultants or advisers of medical (including dental) AND
LEGAL professions or fields' at 2%, while clause (c) separately says that for the legal profession or field 'Tax shall be
deposited as fixed sales tax at the time of filing of each case, appeal or petition' at Rs 500 per case. The rate column
aligns (a)->5%, (b)->2%, (c)->Rs 500 per case, and the table follows that alignment: 16(b) is recorded as medical
(including dental) at 2%, and 16(c) as legal at Rs 500 per case. The overlap in clause (b)'s wording is unresolved in the
printed text; the table does NOT also give legal practitioners a 2% row.

### A3. Serial 38 description wording is garbled in the source
The printed description reads: '[Rental or leasing services involving own or leased property Real estate services involving
own or leased property including rental or leasing services involving own or leased property Leasing or rental services
concerning other goods operator (Renting services in respect of meters installed to track consumption including electricity,
gas, water).' The same garbled text appears in the May 2026 amendments PDF (OCR). The 3% rate is certain; the service
description in the table reproduces the printed words as best they can be read. Scope questions (e.g. exactly which
'other goods' leasing is covered) cannot be settled from this text alone.

### A4. Serial 44, Clarification-II: rate when MRS/SOR/CSR is adjusted upward
Clarification-II says the 2% rate 'shall not apply in cases where upward adjustment has been made in the applicable Market
Rate System (MRS), Schedule of Rates (SOR), Composite Schedule of Rates (CSR) or any other Government notified rate forming
the basis of the original work order, contract or Agreement.' The text does not state which rate applies instead in that
case (presumably 4%, but that is not stated). The 2% row's condition records the carve-out without inventing the fallback rate.

### A5. Serial 44 2% row, input tax adjustment
The Clarification-I text imposing the 2% rate does not itself repeat 'without any input tax adjustment'. The table records
input_tax_adjustable=false for the 2% row because the 2% is a variation of the same serial's reduced-rate provision whose
main 4% rate expressly states no input tax adjustment. This is an inference, flagged here.

### A6. Serial 2 Clarification I (6% for corporate sector), instrument not footnoted
Clarification I extends the 6% digital-payment rate to 'all corporate sector entities, providing services throughout the
provinces', and states that where payment is received in cash the applicable rate is the standard rate. No footnote in the
printed schedule attributes Clarification I to a specific instrument, so the 6% row's effective_from (2026-05-13) follows
the May 2026 proviso it clarifies; the clarification's own instrument date is unverified.

### A7. Serial 11(b) 4% vs serial 44 4%: overlapping provisions, same rate
Serial 11(b) charges 4% on government funded construction projects including ADP/PSDP-funded projects and hydropower
construction; serial 44 charges 4% on all ADP-funded/budgeted projects approved after 1 July 2025. Both say 4%, so there
is no rate conflict. The table keeps both rows because their conditions differ: 11(b) covers PSDP and hydropower and is
limited by Clarification (v) (4% not applicable to ADP projects approved/initiated before 1 July 2025); 44 covers ADP
projects of any kind (construction or otherwise) and adds the 2% rule for 2021-2025 approvals and the social-welfare exemption.

## UNVERIFIED - DO NOT USE (not in rate_table.json)

### U1. Serial 2(iii) clubs: rate for cash / non-digital payment
After the May 2026 substitution (footnote 64), the rate entry for clause (iii) (clubs) is only the 6% digital-payment
proviso: 'Provided that for clause (ii) & (iii) Six Percent (06%) rate shall be applicable where payment against restaurant
and hotel services is received through debit, credit or prepaid cards, mobile wallets or QR scanning...' The previous text
was 'Ten percent (10%) without input tax adjustment:', so the pre-amendment cash rate for clubs was 10%, but the current
printed text states no cash rate for clubs. No row for clubs-paid-in-cash is in the table. Do not answer that question
from this table; it needs the gazette text or a KPRA clarification.

### U2. Serial 44 Clarification-II fallback rate
Where an upward adjustment has been made in MRS/SOR/CSR or another notified rate, the 2% rate does not apply and the text
states no replacement rate. No fallback rate is in the table (see A4).

### U3. Serial 1 telecom, incoming international calls: tax-fraction basis
The Explanation to serial 1 says incoming international call charges 'shall be taxed on tax fraction formula basis only to
the extent to which such charges are shared or received by such domestic service providers treating the charges so shared or
received as tax-inclusive.' This is a valuation rule, not a rate, and no row represents it. It is recorded in the serial 1
row's condition only.
