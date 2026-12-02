# Scholarly APIs, Citation Styles (CSL), & Venue Integrity Reference

## 1. Open Academic API Capabilities (Zero API Key Required)

| Database | Strengths | Coverage & Limitations |
|---|---|---|
| **OpenAlex** (`api.openalex.org`) | 250M+ works, citation counts, open-access PDF links, `is_retracted` flag, DOAJ flag (`is_in_doaj`), country/institution filters (`country_code:id` for Indonesia) | Reconstructs abstracts from inverted index; some publisher abstracts omitted due to copyright. |
| **Crossref** (`api.crossref.org`) | Official DOI registration agency (150M+ records), exact volume/issue/page metadata, funding/ORCID, **Retraction Watch** (`update-to`) integration | Polite pool activated by passing `mailto:` or descriptive `User-Agent`. |
| **DOI Content Negotiation** (`doi.org`) | Returns canonical `application/x-bibtex` (`.bib`) or `application/vnd.citationstyles.csl+json` directly from the registrar | Requires valid registered DOI (`10.xxxx/...`). |
| **Europe PMC / PubMed** | Gold standard for medicine, nursing, public health, biology, clinical trials (`PMID`, `PMCID`, MeSH) | Health/life-sciences focused. |
| **arXiv API** | Latest preprints in CS, AI/ML, physics, mathematics, quantitative finance, statistics | Preprints are **not peer-reviewed**; always check OpenAlex/Crossref to see if a journal/IEEE/ACM version was subsequently published. |

## 2. Navigating Indonesian Literature (SINTA, Garuda, DOAJ)

- **Why OpenAlex + Crossref finds Indonesian papers:** Nearly all accredited Indonesian **SINTA 1–6** and **Garuda (Garba Rujukan Digital)** OJS journals register DOIs through Crossref and are harvested by OpenAlex.
  - Filter papers authored by Indonesian institutions: `--indonesia` (`authorships.countries:id` or `primary_location.source.host_organization.country_code:id`).
  - Filter international open-access reputable journals: `--doaj` (`primary_location.source.is_in_doaj:true`).
- **SINTA Tier & Scopus Quartile Claims:** OpenAlex/Crossref do not return official Kemdiktisaintek SINTA grades (`S1–S6`) or proprietary Scimago/JCR quartiles (`Q1–Q4`) directly in free API payloads. Never guess a journal's current SINTA grade or Scopus quartile—verify on `sinta.kemdiktisaintek.go.id`, `scopus.com`, or `scimagojr.com` via web/browser tools when requested, or mark `[[VERIFY CURRENT INDEXING TIER]]`.

## 3. Venue Quality & Predatory / Hijacked Journal Safeguards

Warn the author immediately if a target venue or cited reference exhibits high-risk red flags:
- **Retracted / Expression of Concern:** `is_retracted == True` in OpenAlex or `update-to` type `retraction` in Crossref. Do **not** cite retracted works as valid evidence (only cite if studying retraction phenomena explicitly).
- **Hijacked / Clone Websites:** Domain mimics a legitimate Scopus/SINTA journal with mismatched ISSN or suspicious Gmail submission addresses—cross-check ISSN against Crossref/DOAJ/portal resmi.
- **Discontinued Indexing:** Confirm that target journals have not been marked *Discontinued* in Scopus or stripped of accreditation.

## 4. Citation Style Language (`.csl`) & BibTeX Conventions

When using **Quarto / Pandoc** (`--citeproc`) or **Typst**, fetch standard `.csl` styles from `https://www.zotero.org/styles/<style-id>`:
- `apa.csl` — APA 7th Edition (Social sciences, psychology, education, many Indonesian campuses & SINTA journals)
- `ieee.csl` — IEEE numeric `[1]` in order of appearance (Electrical engineering, CS, *Jurnal Amplifier*)
- `vancouver.csl` — Medical & health sciences numeric citations
- `chicago-fullnote-bibliography.csl` / `chicago-author-date.csl` — Law, history, humanities, Islamic studies
- `elsevier-harvard.csl` / `springer-basic-author-date.csl` / `nature.csl` — Major international publishers

**BibTeX Hygiene Rules (`references.bib`):**
- Protect capitalization of proper nouns, acronyms, and chemical/gene names in BibTeX titles with braces: `title = {Deep Learning for {COVID-19} Detection in {Indonesia}}` so `IEEE` or `APA` sentence-casing never turns `COVID-19` into `covid-19`!
- Store pure DOIs (`doi = {10.1109/ACCESS.2023.1234567}`, without `https://doi.org/` prefix in the `doi` field unless required by a specific `.bst`).
- Use consistent citekeys: `firstauthorYEARkeyword` (e.g., `vaswani2017attention`, `pratama2024umkm`).
