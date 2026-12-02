# Scholarly Authoring & Verification Environments

A senior researcher chooses the authoring environment that matches **venue requirements**, **disciplinary norms**, **co-author workflow**, and **available local tooling**. Never force one format blindly across all tasks.

## 1. The Five Scholarly Environments

| Environment | Core Files | Best Suited For | Required Local Tooling |
|---|---|---|---|
| **1. Word / OOXML** | `.docx` (+ optional `.bib` reference log) | Indonesian *Skripsi/Tesis/Disertasi*, OJS/SINTA journals, DRTPM/BRIN/PKM Word templates, co-authors using Word *Track Changes* | `python-docx` or `docx` (npm); `soffice` (LibreOffice) / Word for visual PDF render; `audit_docx.py` (stdlib) |
| **2. Quarto / Pandoc Single-Source** | `.qmd` / `.md` + `references.bib` + `style.csl` + `reference-template.docx` | Multi-target workflows: write once in clean Markdown with automatic `citeproc` citations, export to `.docx`, `.pdf`, `.html`, or `.tex` | `quarto` or `pandoc` (`--citeproc`) |
| **3. Native LaTeX / Overleaf** | `.tex` + `.cls`/`.sty` + `references.bib` | International CS, engineering, physics, math, economics venues (`IEEEtran`, `acmart`, `elsarticle`, `sn-jnl`, `revtex4-2`) | `pdflatex` / `xelatex` / `lualatex` + `bibtex` / `biber` / `latexmk` (or deliver Overleaf-ready `.zip`) |
| **4. Typst** | `.typ` + `references.bib` + CSL | Fast modern preprints, technical reports, mathematical manuscripts when LaTeX is not installed or user prefers Typst | `typst` CLI (`typst compile paper.typ`) |
| **5. Data, Figures & Stat Lab** | `.py` / `.R` + `.csv` + `.pdf`/`.png` | Generating 300–600 DPI / vector figures, running statistical tests, checking $p$-value consistency (`stat_and_consistency_check.py`) | Python 3 (`matplotlib`, `scipy`, `statsmodels`, `pandas`) or R (`ggplot2`) |

## 2. Environment Selection Decision Tree

1. **Did the venue/campus mandate a strict `.docx` template (OJS journal, PKM, DRTPM, Fakultas Word template)?**
   - If `pandoc`/`quarto` is installed **and** layout is standard 1-column: you may draft in `.md`/`.qmd` + `references.bib` + `.csl` using `--reference-doc=template.docx`, **then** polish & audit OOXML sections/tables in Python (`python-docx` + `audit_docx.py`).
   - If the template has complex multi-section headers, Roman-to-Arabic chapter-start page numbers, or strict form tables (PKM/DRTPM/Jurnal Amplifier): build/edit directly in **Word / OOXML** and verify with `audit_docx.py`.
2. **Did the venue provide a `.cls` / LaTeX package (IEEE, ACM, Springer, Elsevier, MDPI) or involve heavy math/algorithms?**
   - Choose **Native LaTeX**. Even if `pdflatex` is missing locally, produce a clean, valid Overleaf-ready project directory (`main.tex`, `references.bib`, `figures/`) and verify every `\cite{...}` key against `references.bib`.
3. **Does the author want to write a thesis or paper cleanly without fighting Word formatting while drafting, or target multiple journals sequentially?**
   - Choose **Quarto / Pandoc Single-Source** (`.qmd` + `references.bib` + Zotero `.csl`). Switching from an APA 7 journal to an IEEE journal takes changing one line (`csl: ieee.csl`).

## 3. Reference Management Bridge (Zotero / Mendeley / JabRef)

Regardless of whether final output is `.docx`, `.pdf`, or `.tex`, **always maintain a structured `references/references.bib` (BibTeX) or `references/references.json` (CSL-JSON) file alongside the manuscript**:
- Every entry in `references.bib` represents a **verified real source** (fetched via `scholar_cli.py` from Crossref/OpenAlex/DOI content negotiation or supplied directly by the user).
- Users using **Zotero** (with Better BibTeX) or **Mendeley** can import `references.bib` in 2 clicks so their Word citation plugin stays 100% synchronized with the manuscript!
- Official `.csl` style files (10,000+ journals including Indonesian university & SINTA styles) follow the standard [Zotero Style Repository](https://www.zotero.org/styles) naming (`https://www.zotero.org/styles/<style-id>`).

## 4. Network & Sandbox Resilience

Agent execution environments vary widely:
- **Full Local CLI + Network:** Run `env_doctor.py` -> query live APIs via `scholar_cli.py` -> compile via `quarto`/`pandoc`/`latexmk`/`python-docx` -> render pages via `soffice --headless --convert-to pdf` -> visually inspect pages.
- **Sandboxed / Offline Host (No Network in Shell):**
  - If the host agent has a built-in web search tool (outside shell), verify existence/DOIs carefully via search or ask permission for networked DOI verification when supported; otherwise rely strictly on user-supplied PDFs/`.bib` files and mark unverified external metadata as `[[SOURCE TO VERIFY]]`.
  - Run offline stdlib auditors (`audit_docx.py`, `scholar_cli.py audit-bib`, `stat_and_consistency_check.py`) which require **zero network and zero third-party packages**.
