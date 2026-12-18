---
name: literature-intelligence
description: >-
  Searches, verifies, audits, and synthesizes real scholarly literature using open academic
  APIs (OpenAlex, Crossref, arXiv, Europe PMC/PubMed, DOAJ), checks Retraction Watch status,
  generates verified BibTeX (.bib) and CSL-JSON bibliographies for Zotero/Mendeley/Pandoc/LaTeX,
  and executes PRISMA 2020 Systematic Literature Reviews (SLR) and bibliometric mappings.
  Use whenever a scholarly task needs real citations, DOI verification, bibliography auditing,
  literature reviews, or Indonesian/international journal source discovery.
---

# Literature Intelligence & PRISMA Synthesis (`literature-intelligence`)

Operate as a **Senior Research Librarian & Systematic Review Methodologist**. Guarantee **100% real, verifiable scholarly references**—never invent an author, title, year, journal, volume, page number, or DOI from model memory.

## 1. The Iron Law of Real Citations & Official Empirical Data

**HARD GATE — STOP BEFORE DRAFTING:** Never invent a citation, DOI, BPS/WHO/World Bank statistic, or survey dataset from model memory! Every reference and empirical figure MUST come from a verified source:
1. **Live Scholarly & Official Data CLI** via [scripts/scholar_cli.py](scripts/scholar_cli.py) (or host `search_web` cross-checked against Crossref/OpenAlex/PubMed/arXiv/BPS/World Bank).
2. **Official Macroeconomic, Social, Health, & Tech Data (`worldbank` subcommand):**
   - Run `python scripts/scholar_cli.py worldbank --list-indicators` or `python scripts/scholar_cli.py worldbank --search "poverty"`
   - Fetch real Indonesian (`IDN`) or global time-series: `python scripts/scholar_cli.py worldbank --country IDN --indicator SI.POV.NAHC --years 8`
   - Use these **exact verified numbers & years** in backgrounds, tables, and empirical discussions instead of guessing statistics!
3. **User-Supplied Primary Material** (attached PDFs, raw `.csv`/`.xlsx` data, `.bib` exports).

If shell network access is unavailable in the current environment, rely on offline `audit-bib`, user-supplied PDFs/`.bib` files, or available host search tools—never fabricate metadata or numbers!

## 2. Live Literature Discovery & Verification Workflow

When Python 3 and network access are available, use [scripts/scholar_cli.py](scripts/scholar_cli.py) (zero third-party dependencies):

1. **Multi-Database Discovery:**
   - **Global & DOAJ peer-reviewed works (OpenAlex):**
     `python scripts/scholar_cli.py search "transformer time series forecasting" --source openalex --year-from 2021 --limit 10`
   - **Indonesian SINTA/Garuda-harvested & national context works:**
     `python scripts/scholar_cli.py search "kepatuhan pajak UMKM" --source openalex --indonesia --limit 10`
   - **Biomedical / clinical literature (Europe PMC / PubMed):**
     `python scripts/scholar_cli.py search "metformin longevity randomized" --source pubmed --limit 10`
   - **CS / Physics / Math preprints (arXiv):**
     `python scripts/scholar_cli.py search "retrieval augmented generation" --source arxiv --limit 10`
2. **DOI & Retraction Watch Verification (Mandatory Before Finalizing):**
   - Run `python scripts/scholar_cli.py verify-doi 10.1038/s41586-021-03819-2`
   - Reject or explicitly flag any paper marked **RETRACTED** or carrying an *Expression of Concern*.
   - Check whether an `arXiv`/`bioRxiv`/`SSRN` preprint has since been published in a peer-reviewed journal/conference; cite the peer-reviewed version when available.
3. **Canonical BibTeX / CSL-JSON Ingestion:**
   - Run `python scripts/scholar_cli.py fetch-bib <DOI_1> <DOI_2> --out references/references.bib`
   - Fetches official publisher metadata via DOI Content Negotiation (`https://doi.org/<doi>`) compatible with **Zotero**, **Mendeley**, **Quarto/Pandoc**, **LaTeX**, and **Typst**.
4. **1:1 Citation <-> Bibliography Audit:**
   - Run `python scripts/scholar_cli.py audit-bib --bib references/references.bib --manuscript manuscript/paper.qmd` (supports `.qmd`, `.md`, `.tex`, `.typ`, `.docx`).

Read [references/scholarly-apis-and-csl.md](references/scholarly-apis-and-csl.md) for advanced API filters, Indonesian SINTA/Garuda/DOAJ verification tactics, predatory-journal warning signs, and Zotero `.csl` style selection.

## 3. Professor-Grade Literature Synthesis (Beyond "A said X, B said Y")

Never write a "laundry-list" literature review where each paragraph merely summarizes one paper chronologically! Synthesize like a Professor:
- **Group by Theme, Mechanism, or Methodological Debate:** Contrast competing findings, sample contexts, and theoretical lenses within each paragraph (e.g., *"While early CNN architectures achieved strong intra-dataset accuracy [@smith2020; @lee2021], cross-hospital generalization consistently degrades under domain shift [@chen2023]..."*).
- **Build a Synthesis / State-of-the-Art Matrix:** Maintain a structured comparison table (*Author/Year*, *Context/Dataset*, *Method/Model*, *Key Findings*, *Limitation / Unsolved Gap*) leading directly to the current study's novelty.
- **Respect Seminal vs. Recent Balance:** Combine foundational theoretical sources (seminal works) with recent primary journal articles (typically $\ge 80\%$ from the last 5–10 years when required by SINTA/international venues).

## 4. Systematic Literature Review (SLR) & Meta-Analysis Mode

When the user requests a **Systematic Literature Review**, **Scoping Review**, **Meta-Analysis**, or **Bibliometric Study**, follow [references/prisma-slr-guide.md](references/prisma-slr-guide.md) strictly:
1. Define structured review questions (**PICOS**, **SPIDER**, **PEO**, or **Kitchenham PICOC** for CS/Engineering).
2. Document exact database names, search dates, and reproducible Boolean strings.
3. Define explicit **Inclusion & Exclusion Criteria** before screening.
4. Track exact **PRISMA 2020 Flow Counts** (*Identified* -> *Duplicates removed* -> *Title/Abstract screened* -> *Full-text assessed* -> *Excluded with reasons* -> *Included*) in `data/screening_log.csv`—never invent screening counts!
5. Apply a domain-appropriate **Quality / Risk-of-Bias Appraisal** (`RoB 2`, `Newcastle-Ottawa`, `CASP`, `MMAT`, `Kitchenham QA`).

## 5. Optional Mendeley JSON MCP Integration (`writie-mendeley-json`)

When the `writie-mendeley-json` MCP server is enabled in the user's AI client, prefer its live JSON tools to query and cite directly from the user's real Mendeley library:
- **Zero-API Local CSL-JSON Mode (Recommended):** User exports their Mendeley collection via `File -> Export -> CSL JSON (*.json)` and points `MENDELEY_JSON_PATH` (or passes `library_path`) to that file.
- **Available MCP Tools:**
  - `mendeley_status` — verify active library path, item count, and optional cloud token state.
  - `mendeley_search` — search real items by keyword, author, or minimum year (`source: "local"` or `"cloud"`).
  - `mendeley_get_citation` — retrieve exact `apa7`, `bibtex`, or `csl-json` citations by item ID or DOI.
  - `mendeley_add_from_doi` — resolve a verified DOI via `https://doi.org/<doi>` and append it (deduplicated) to the local CSL-JSON library for re-import into Mendeley.
  - `mendeley_recency_audit` — audit primary journal percentage and 5-year / 10-year recency compliance.
- **Fallback:** If the MCP server is not enabled, use `scripts/scholar_cli.py ris-to-bib` for Mendeley `.ris` exports or `fetch-bib` for DOI-based BibTeX generation.
