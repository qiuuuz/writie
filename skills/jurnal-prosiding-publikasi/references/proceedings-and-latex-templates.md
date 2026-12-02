# Conference Proceedings & International Publisher Templates Reference

Always verify the exact current **Call for Papers (CFP)** or **Guide for Authors** of the target conference/journal, as page limits and anonymization rules change per edition.

## 1. Major Conference Proceedings Profiles

| Venue / Series | Standard Class / Template | Typical Geometry & Columns | Citation Style | Critical Camera-Ready / Review Rules |
|---|---|---|---|---|
| **IEEE Conferences** | `\documentclass[conference]{IEEEtran}` (or IEEE Word A4/Letter template) | 2 columns, `10 pt` Times, typically **6 pages** (+1–2 paid overlength pages if allowed) | Numeric `[1]` in order of appearance (`IEEEtran.bst`) | **No page numbers, headers, or footers** on camera-ready PDF; all fonts must be embedded (IEEE PDF eXpress); check US Letter vs. A4 CFP rule! |
| **ACM Conferences** | `\documentclass[sigconf,review,anonymous]{acmart}` (review) -> `[sigconf]` (camera-ready) | 2 columns, Linux Libertine/Biolinum (`acmart`), typically **8–12 pages** + references | `ACM-Reference-Format` (numbered `[1]` or author-year per SIG) | Requires **CCS Concepts** (`\ccsdesc`), `\keywords`, and rights management block; never override `acmart` margins or `vspace` hacks! |
| **Springer LNCS / CCIS / LNBIP** | `\documentclass[runningheads]{llncs}` | **1 column**, tight LNCS textblock (`122 × 193 mm`), typically **12–15 pages** (full) / **6–8 pages** (short) | `splncs04.bst` (numbered `[1]`, alphabetical by surname; older `splncs03` was appearance order—check CFP!) | Include `\orcidID{...}` only if verified; running heads via `\titlerunning` and `\authorrunning`. |
| **AIP / IOP (JPCS / IOP EES) / Atlantis Press** | Publisher Word `.docx` or LaTeX class (`jpconf` / `aipproc`) | 1 column (IOP/AIP single-col) or 2 columns depending on series; A4 | Numeric `[1]` (Vancouver/IOP/AIP style) | Very strict margin & title-spacing automated PDF checks—never alter template styles, headers, or page numbers! |

## 2. Major International Journal LaTeX Classes

- **Elsevier (`elsarticle.cls`):**
  - Review submission: `\documentclass[preprint,12pt]{elsarticle}` (1-column, comfortable review spacing, line numbers via `\usepackage{lineno}`).
  - Final / 2-column preview: `\documentclass[final,5p,times,twocolumn]{elsarticle}`.
  - Often requires **Highlights** in a separate file (3–5 bullets, **max 85 characters per bullet including spaces**), **Graphical Abstract** (optional/mandatory by journal), and **CRediT** author contributions + **Declaration of Generative AI** if AI assisted writing.
- **Springer Nature (`sn-jnl.cls`):**
  - Choose bibliography option matching journal: `sn-mathphys-num`, `sn-aps`, `sn-vancouver-num`, `sn-apa`, or `sn-basic`.
  - Mandatory structured **Declarations** section before References (*Funding, Competing interests, Ethics approval, Consent, Data/Materials/Code availability, Author contribution*).
- **MDPI / IEEE Access / PLOS ONE / Taylor & Francis / Wiley:**
  - Check whether the journal accepts **Format-Free Initial Submission** (clean 1-column PDF/DOCX with readable figures inline and consistent references) vs. strict template enforcement on initial upload.

## 3. LaTeX Quality & Overleaf Portability Checklist

1. **Zero margin/spacing cheating:** Never inject negative `\vspace{-4mm}`, `\baselinestretch{0.92}`, or custom `\geometry{...}` into conference templates (`IEEEtran`, `acmart`, `llncs`)—automated publisher scripts desk-reject modified geometry!
2. **Clean bibliography:** Compile cleanly without `[?]` unresolved citations or multiply-defined labels; protect acronyms in `.bib` titles with `{ braces }`.
3. **Vector graphics first:** Include plots/diagrams as `.pdf` (vector) via `\includegraphics[width=\columnwidth]{figures/fig1.pdf}` rather than blurry low-DPI screenshots; use `booktabs` (`\toprule`, `\midrule`, `\bottomrule`) without vertical bars `|`.
4. **Portable folder layout:** Use relative forward-slash paths (`figures/...`, `references.bib`) so zipping the folder uploads directly into **Overleaf** or **arXiv** without path errors.
