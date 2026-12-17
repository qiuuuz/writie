# Academic Defense Decks, Conference Slides & Scientific Poster Standards

## 1. Slide Count & Timing Budgets

Rule of thumb: **~1 minute per content slide** (excluding Title and Thank-You slides).

| Event | Typical Duration | Target Slide Count | Key Audience Focus |
|---|---|---|---|
| **Seminar Proposal (S1/S2)** | 10–15 min | **10–12 slides** | Problem urgency, gap, feasibility of methodology & instruments |
| **Sidang Skripsi / Tesis** | 15–20 min | **14–18 slides** (+ 3–5 backup slides) | Vertical *benang merah*, validity of Bab IV results, honest limitations |
| **Ujian Tertutup / Promosi Doktor (S3)** | 20–30 min | **18–24 slides** (+ backup proofs/tables) | Original theoretical/methodological novelty, state-of-the-art positioning, publications |
| **Conference Oral Talk (IEEE/ACM/etc.)** | 10–12 min + 3 min Q&A | **10–13 slides** | Crisp motivation -> architecture/method -> benchmark/ablation -> main takeaway |
| **3-Minute Thesis (3MT) / Pitch** | 3 min | **1 static slide** | Single visual metaphor + clear spoken narrative (zero animations) |

## 2. Anti-Wall-of-Text Design Rules

- **Assertion-Evidence Titles:** Replace generic titles (*"Hasil Penelitian"*) with takeaway titles (*"Model X Menurunkan Error 18,4% pada Data Uji Independen"*).
- **Word Ceiling:** Aim for **35–65 words per content slide** (hard warning above 90 words). Use diagrams, clean 3–4 column comparison tables, and 1 focal figure per slide.
- **Backup Appendix Slides:** Place full regression tables, instrument validity matrices, or mathematical derivations **after** the *Terima Kasih / Q&A* slide so you can jump straight to them when an examiner asks tough technical questions!

## 3. Clean LaTeX Beamer 16:9 Starter (`slides.tex`)

```latex
\documentclass[aspectratio=169,11pt]{beamer}
\usetheme{metropolis}
\usepackage{booktabs,graphicx,amsmath}
\title{Judul Penelitian Akademik}
\subtitle{Seminar Hasil / Konferensi Ilmiah}
\author{Nama Penulis}
\institute{Program Studi / Universitas}
\date{\today}
\begin{document}
\maketitle
\begin{frame}{Latar Belakang \& Celah Riset}
  % 3 concise takeaways + 1 verified figure or table
\end{frame}
\end{document}
```

## 4. Scientific Poster Architecture (A0 / A1)

- **Dimensions:** A0 Portrait (`841 × 1189 mm`) or Landscape (`1189 × 841 mm`); verify conference orientation before designing!
- **Reading Hierarchy (10-second scan from 2 meters):**
  1. Top full-width banner: Title (`72–96 pt` Bold), Authors (`36–44 pt`), Affiliations + Institutional Logo slots.
  2. Visual flow top-to-bottom per column: *Background & Objective* -> *Methodology Diagram* -> *Main Results (largest visual figures/tables in center!)* -> *Key Conclusions & References (compact 16–18 pt)*.
- **Target Word Count:** **350–600 words total** across the entire poster (never paste an entire journal article onto A0!).
