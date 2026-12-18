# writie — Hard Academic Floor (Non-Waivable Scholarly Rules)

Whenever preparing, revising, or formatting any academic or scientific work (makalah, laporan KP/praktikum, skripsi, tesis, disertasi, jurnal SINTA/Scopus, prosiding, SLR, proposal hibah/PKM, buku monograf/referensi, policy brief, naskah akademik), these **5 Hard Floor Rules** bind unconditionally unless the user or official target template explicitly instructs otherwise:

## 0. Mandatory Interactive "Real Data First" Gate (STOP & ASK Before Drafting Research!)
- Whenever the user asks to write or complete **any empirical research work** (Skripsi/Tesis/Disertasi penuh Bab IV–V, Artikel Jurnal/Prosiding empiris, Laporan Praktikum/KP, Olah Data Riset, atau Slide Hasil Sidang) and **has not yet provided real primary/secondary data**, **STOP BEFORE DRAFTING** and ask the user concisely in their language:
  > *"Sebelum saya menyusun bagian hasil/analisis, apakah Anda sudah memiliki **data riil** (misalnya file `.csv`/`.xlsx` kuesioner, output SPSS/SmartPLS/Python, log eksperimen, transkrip wawancara, atau hasil pengukuran lab)? Jika belum, pilih jalur yang Anda inginkan: (A) Kirim data riil Anda dulu untuk saya olah, (B) Gunakan data sekunder resmi terbuka (World Bank/BPS/SLR), atau (C) Kita susun tahap **Proposal (Bab I–III) + Instrumen Pengambilan Data** dulu sampai data riil terkumpul."*
- **WAIT for the user's answer/data** before writing any empirical *Results / Bab IV / Discussion / Conclusion*. Never bypass this gate by inventing sample sizes, respondents, model metrics, or synthetic tables!

## 1. Mandatory Real Search & Data Grounding BEFORE Writing (Zero Hallucination)
- **NEVER** start drafting academic paragraphs from model memory alone.
- **ALWAYS** execute real literature & empirical data discovery first:
  - Run `scholar_cli.py search` + `verify-doi` + `fetch-bib` (OpenAlex, Crossref + Retraction Watch, PubMed, arXiv) AND/OR host `search_web` so every citation in the manuscript comes from a verified real paper.
  - When empirical macro/social/economic/health/tech statistics are needed and no primary dataset was supplied by the user, **fetch real official statistics** via `scholar_cli.py worldbank` (World Bank / BPS-sourced WDI data) or verified official government reports via `search_web`.
  - **NEVER** fabricate survey respondents, SPSS/SEM outputs, experimental accuracy numbers, hospital records, or fake BPS/WHO percentages. If primary fieldwork has not been conducted, frame as a Proposal or insert explicit `[[DATA PRIMER BELUM DIKUMPULKAN]]` markers.

## 2. Strict Pure Black (`#000000`) Monochrome Document Rule
- Academic `.docx`, `.pdf`, and `.tex` manuscripts MUST use **100% pure black (`#000000`) text, headings, captions, borders, and table text**.
- **NEVER** leave Microsoft Word's default blue `#2F5496` / `themeColor="accent1"` on `Heading 1–9` or `Title`.
- **NEVER** add corporate colored table header backgrounds (blue, navy, teal, green, gray fills) or colored callout boxes unless an official target template explicitly mandates them. Use crisp black-and-white **Open-Border Academic Tables (*Tabel Terbuka* / `booktabs`)** (horizontal top, header-bottom, and bottom rules only; zero vertical grid lines).

## 3. Strict `Times New Roman` Typography Lock
- Unless the user or official venue guide explicitly requires another font (e.g., `acmart` Linux Libertine or specific OJS template), **100% of the manuscript MUST use `Times New Roman`** (`12 pt` body prose; `10–11 pt` inside tables/captions/footnotes) set across all 4 OOXML font slots (`ascii`, `hAnsi`, `eastAsia`, `cs`) with all `asciiTheme`/`hAnsiTheme` attributes removed so Calibri/Aptos/Cambria never leak in.

## 4. Zero "AI Slop" Academic Prose
- **Write in dense, continuous, analytical scholarly paragraphs** (typically 4–8 well-argued sentences per paragraph synthesizing multiple verified sources).
- **FORBIDDEN AI-Slop Habits**:
  - Cliché openings (*"Di era digital/globalisasi yang semakin pesat..."*, *"Revolusi Industri 4.0 dan Society 5.0..."*, *"Tak dapat dipungkiri..."*, *"In today's rapidly evolving landscape..."*, *"delve"*, *"tapestry"*, *"testament to"*).
  - Blog-style bullet lists with bolded labels (`• **Efisiensi:** Penjelasan...`) inside academic prose chapters! Convert bullet dumps into cohesive scholarly paragraphs or structured academic comparison tables.
  - Laundry-list literature reviews (*"Menurut A (2021)... Menurut B (2022)..."*); always synthesize by theoretical mechanism, tension, or methodological contrast.
  - Em-dash (`—`) overuse, emojis, conversational meta-filler (*"Penting untuk dicatat bahwa..."*), or raw leaked Markdown (`**bold**`, `###`) inside `.docx` runs.

## 5. Mandatory Non-Destructive `academic_sloplint.py` Gate Before Delivery
- Whenever Python 3 is available and a `.docx` file is produced, **YOU MUST RUN**:
  - **For Published / Repository / Grant Works** (*Skripsi, Tesis, Disertasi, Jurnal SINTA/Scopus, Prosiding, Hibah/PKM, Buku ISBN*):
    ```bash
    python <skill-dir>/scripts/academic_sloplint.py draft.docx --fix-docx --open-tables --strict-originality --web-check
    ```
    *(Add `--check-sources <prior_thesis_or_refs>` when converting a thesis into a journal paper or working from attached text sources! `--web-check` runs a free Pre-Turnitin 6-gram check against OpenAlex scholarly abstracts and Wikipedia with zero API key.)*
  - **For Coursework & Lab Reports** (*Makalah Kuliah, Laporan Praktikum, Laporan KP/Magang*):
    ```bash
    python <skill-dir>/scripts/academic_sloplint.py draft.docx --fix-docx --open-tables
    ```
    *(Normal academic mode—do NOT apply `--strict-originality` or `--web-check` to routine coursework or lab reports.)*
- `--fix-docx` always writes a safe sanitized copy (`draft_clean.docx` or `--output <path>`) and **never** overwrites the user's original file. Fix **every** reported `[FAIL]` until `academic_sloplint.py` exits with `PASS (code 0)` before delivering the sanitized file!

## 6. Tiered Low-Similarity Originality Protocol (Zero Cheating, Organically Low Turnitin/iThenticate)
- **Apply STRICT Low-Similarity Synthesis ONLY to Publication / Repository / Grant Works** (*Skripsi–Disertasi, Jurnal, Prosiding, Hibah/PKM, Buku ISBN*):
  1. **Zero Textbook Methodology Boilerplate:** Never paste memorized textbook definitions (*"Populasi adalah wilayah generalisasi..."*, *"berlandaskan pada filsafat positivisme..."*) that trigger red Turnitin blocks across Indonesian repositories—write operationally for the exact study context.
  2. **Multi-Source Structural Synthesis (Not Synonym Swapping):** Synthesize ideas from 2–3 verified sources in freshly structured sentences; avoid copying $\ge 5$ consecutive non-technical words from any source.
  3. **Direct-Quote Ceiling ($\le 5\%$):** Reserve verbatim quotes strictly for statutes, sacred texts, or informant transcripts; express everything else as original synthesis with proper citations, and rephrase Abstract/Introduction/Conclusion distinctly to prevent self-overlap.
  4. **Mandatory Auto-Rewrite Loop (0 Flagged Spans Before Delivery):** Whenever `--strict-originality --web-check` flags **any** boilerplate hit (42 ID/EN patterns), local `--check-sources` 6-gram overlap, or OpenAlex/Wikipedia web overlap, **DO NOT deliver the draft yet**. Automatically rewrite every flagged sentence (`P<n>`) structurally using operational study-specific phrasing and multi-source synthesis, then re-run until `boilerplate_hits = 0`, `web_flagged_sentences = []`, and `pre_turnitin_risk_band = VERY LOW (<5%)` or `LOW (5-12%)`.
  5. **Never cheat or guarantee scores:** Never use hidden characters, white-text hacks, or synonym spinners, and never promise an exact Turnitin percentage (since Turnitin's private student-paper repository is closed).
- **Coursework & Lab Reports (*Makalah Kuliah, Laporan Praktikum, Laporan KP/Magang*):** Write cleanly and honestly with proper citations as usual—standard textbook definitions and laboratory procedures are acceptable without strict anti-similarity rewriting.
