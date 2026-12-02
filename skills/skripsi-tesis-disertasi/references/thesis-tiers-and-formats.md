# S1 Skripsi, S2 Tesis, & S3 Disertasi Reference (Standards & Multi-Environment Templates)

## 1. KKNI Epistemic Matrix (S1 vs. S2 vs. S3)

| Dimension | S1 — Skripsi (KKNI Level 6) | S2 — Tesis (KKNI Level 8) | S3 — Disertasi (KKNI Level 9) |
|---|---|---|---|
| **Core Contribution** | Accurate **application/testing** of established theory, method, or engineering design on a specific problem | **Development, extension, or critical synthesis** of theory/methods; solving complex/interdisciplinary problems | **Original scientific novelty (*kebaharuan*)**—new theory, model, algorithm, or philosophical/methodological breakthrough |
| **Literature Depth** | Foundational textbooks + 15–30 primary journal articles (mostly last 5–10 years) | Critical synthesis of 40–80+ primary national/international peer-reviewed articles | Exhaustive global state-of-the-art mastery (100+ primary works across foundational & frontier Q1 venues) |
| **Methodology Bar** | Valid execution of 1 standard quantitative, qualitative, DSR/R&D, or legal method | Comparative models, deeper construct/econometric validation, mixed-methods, or robustness checks | Novel estimator/architecture/framework, multi-stage validation, formal proof, or deep theoretical reconstruction |
| **Publication Link** | Often paired with OJS/SINTA or repository manuscript | Commonly paired with SINTA 1–2 or international conference/journal | Typically requires international reputable journal publication(s) (Scopus/WoS) per *Pascasarjana* regulation |

> **Article-Based / Stapled Dissertation Option (S2/S3):** Some graduate programs use a *Three-Paper / Stapled Dissertation* format (*Introduction umbrella chapter* -> *Paper 1, Paper 2, Paper 3* -> *General Discussion & Synthesis*). Confirm whether the graduate school requires traditional *Bab I–V/VI* monograph format or article-based format!

## 2. Indonesian Word (`.docx`) Fallback Baseline

Use **only** when the official campus/faculty/*Pascasarjana* guide leaves an item unspecified (always log assumptions):

| Element | Fallback Value | Implementation Rule |
|---|---|---|
| **Paper & Orientation** | A4 (`210 × 297 mm`), portrait | Verify every section; isolate wide appendices/tables in dedicated landscape sections. |
| **Margins** | Top `4 cm`, Left `4 cm`, Bottom `3 cm`, Right `3 cm` | Check every section (`4-4-3-3` binding standard; some campuses use `4-3-3-3` or `3-4-3-3`). |
| **Body Font & Spacing** | Times New Roman `12 pt`, Double (`2.0`) | Set on `Normal` across all 4 OOXML font slots (`ascii`, `hAnsi`, `eastAsia`, `cs`), `Before/After = 0 pt`, justified, `1.25 cm` first-line indent. |
| **Single-Spaced (`1.0`) Zones** | *Abstrak* (150–250 words), block quotes ($\ge 40$ words), tables, captions, footnotes, within *Daftar Pustaka* items | Add `6–12 pt` after each *Daftar Pustaka* entry and hanging indent `1.25 cm`. |
| **Headings** | `Heading 1` (*BAB I*): `14 pt` Bold Centered UPPERCASE; `Heading 2–3`: `12 pt` Bold Left | Never skip heading levels; enable `Keep with next` on all headings and above-table captions. |
| **Pagination** | Front matter: `i, ii, iii...` (bottom-center); Main text: `1, 2, 3...` | Put each *Bab* in a `Next Page` section with `Different First Page` enabled when chapter-start numbers sit **bottom-center** and subsequent pages sit **top-right**. |
| **Tables (*Tabel Terbuka*)** | Horizontal top, header-bottom, and bottom rules only | Zero vertical lines; repeat header row (`w:tblHeader`) and prevent mid-row splits (`w:cantSplit`). Title **above** table; source note (`10 pt`) **below**. |
| **Figures & Equations** | Figure caption **below** image; Equation number `(Bab.No)` right-aligned | Set `Keep with next` on the image paragraph so image + caption stay together; use native OMML/LaTeX math. |

## 3. Quarto Multi-Chapter Thesis Configuration (`_quarto.yml`)

When authoring in **Quarto** so a single codebase compiles cleanly to both `.docx` (for advisor review) and `.pdf` (via XeLaTeX/LuaLaTeX):

```yaml
project:
  type: book
  output-dir: submission

book:
  title: "Judul Skripsi / Tesis / Disertasi"
  author: "Nama Penulis (NIM)"
  chapters:
    - index.qmd          # Abstrak & Pengantar
    - bab1-pendahuluan.qmd
    - bab2-tinjauan-pustaka.qmd
    - bab3-metode.qmd
    - bab4-hasil-pembahasan.qmd
    - bab5-penutup.qmd
    - references.qmd

bibliography: references/references.bib
csl: references/apa.csl
lang: id

format:
  docx:
    reference-doc: references/kampus-template.docx
    toc: true
    number-sections: true
  pdf:
    documentclass: report
    papersize: a4
    geometry:
      - top=40mm
      - left=40mm
      - bottom=30mm
      - right=30mm
    mainfont: "Times New Roman"
    fontsize: 12pt
    linestretch: 2.0
```

## 4. Native LaTeX Thesis Skeleton (`main.tex`)

When targeting **LaTeX** (`xelatex` / `pdflatex` + `biblatex` or `natbib`):

```latex
\documentclass[12pt,a4paper,oneside]{report}
\usepackage[top=4cm,left=4cm,bottom=3cm,right=3cm]{geometry}
\usepackage{setspace}
\usepackage{booktabs}      % Tabel terbuka (\toprule, \midrule, \bottomrule)
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage[indonesian]{babel}
\usepackage{hyperref}

\doublespacing
\begin{document}
\pagenumbering{roman}
% Front matter (\include{frontmatter/abstrak}, \tableofcontents, \listoftables, \listoffigures)
\clearpage
\pagenumbering{arabic}
% Chapters (\include{chapters/bab1} ... \include{chapters/bab5})
\singlespacing
\bibliographystyle{apalike} % or campus/biblatex style
\bibliography{references/references}
\end{document}
```
