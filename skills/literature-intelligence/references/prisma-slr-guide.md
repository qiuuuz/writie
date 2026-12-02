# PRISMA 2020 Systematic Literature Review (SLR) & Scoping Review Protocol

Follow this protocol whenever preparing a **Systematic Literature Review (SLR)**, **Meta-Analysis** (**PRISMA 2020**), **Scoping Review** (**PRISMA-ScR**), or **Software Engineering / CS Systematic Mapping Study** (**Kitchenham & Charters**).

## 1. Formulate Structured Review Questions

Choose the question framework matching the discipline before searching:

| Discipline | Framework | Components |
|---|---|---|
| Medicine / Health / Intervention | **PICOS** | **P**opulation, **I**ntervention, **C**omparator, **O**utcomes, **S**tudy design |
| Qualitative / Mixed-Methods | **SPIDER** | **S**ample, **P**henomenon of Interest, **D**esign, **E**valuation, **R**esearch type |
| Observational / Exposure | **PEO** | **P**opulation, **E**xposure, **O**utcome |
| Computer Science / Engineering / IS | **PICOC** (Kitchenham) | **P**opulation, **I**ntervention, **C**omparison, **O**utcome, **C**ontext |
| Management / Organization | **CIMO** | **C**ontext, **I**ntervention, **M**echanism, **O**utcome |

## 2. Reproducible Search Strategy

A rigorous SLR must allow another researcher to re-run the exact query:
1. Query **at least 2–4 complementary databases** (e.g., OpenAlex + Crossref + PubMed/arXiv/Scopus/IEEE Xplore/DOAJ) to minimize database bias.
2. Record in `data/search_protocol.md`:
   - Exact **Boolean query string** (`("large language model*" OR "LLM") AND ("clinical decision" OR "diagnosis")`) adapted per database syntax.
   - Exact **date of search execution**, date-range filters, language filters, and document-type filters (e.g., peer-reviewed journal & conference articles only; excluding editorials/errata).
3. Protocol Registration (when applicable): Note **PROSPERO** (health SLRs) or **OSF Registries** (cross-disciplinary SLRs/scoping reviews)—never invent a registration ID!

## 3. Explicit Eligibility Criteria & Auditable Screening Log

Define clear **Inclusion Criteria (IC1..ICn)** and **Exclusion Criteria (EC1..ECn)** upfront. Maintain `data/screening_log.csv` with columns:
`record_id, doi, title, authors, year, source_db, stage1_decision, stage2_decision, exclusion_reason, quality_score`

Track exact **PRISMA 2020 Flow Diagram** numbers solely from actual records processed:
1. **Identification:** Records identified from each database ($n_1, n_2, \dots$) -> Duplicates removed ($n_{\text{dup}}$).
2. **Screening:** Records screened by title/abstract ($n_{\text{screen}}$) -> Records excluded ($n_{\text{excl1}}$).
3. **Eligibility (Full-Text):** Reports sought for retrieval -> Reports not retrieved -> Full-text reports assessed ($n_{\text{ft}}$) -> Reports excluded **with itemized count per reason** (e.g., wrong population $n=4$, no empirical evaluation $n=7$).
4. **Included:** Final studies included in qualitative synthesis ($n_{\text{qual}}$) and quantitative meta-analysis ($n_{\text{meta}}$).

> **Integrity Rule:** Never fabricate PRISMA funnel numbers (e.g., pretending 1,240 papers were screened when only 30 API records were retrieved). If conducting an AI-assisted rapid/scoping search over API-retrieved records, report the **exact** number of retrieved and screened records transparently!

## 4. Risk of Bias & Quality Appraisal

Include a structured quality assessment table matched to the included study designs:
- **Randomized trials:** Cochrane **RoB 2**
- **Non-randomized / observational:** **ROBINS-I** or **Newcastle-Ottawa Scale (NOS)**
- **Qualitative studies:** **CASP Qualitative Checklist** or **JBI**
- **Mixed-methods collections:** **MMAT** (Mixed Methods Appraisal Tool)
- **CS / Software Engineering / AI empirical studies:** **Kitchenham Quality Checklist** (dataset clarity, baseline comparison fairness, ablation/statistical testing, reproducibility/code availability)

## 5. Data Extraction & Synthesis

- **Qualitative / Thematic Synthesis:** Present an evidence extraction table + cross-study thematic synthesis + taxonomy/conceptual framework + explicit research agenda (open gaps for future work).
- **Quantitative Meta-Analysis:** Report effect size metric (SMD / Hedges' $g$, Odds Ratio, Risk Ratio, Fisher's $z$), fixed- vs. random-effects model justification (e.g., REML / DerSimonian-Laird), heterogeneity statistics ($I^2$, $\tau^2$, Cochran's $Q$), forest plot, subgroup/sensitivity analyses, and publication bias checks (funnel plot / Egger's test when $k \ge 10$).
