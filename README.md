<div align="center">

  <img src="./docs/assets/writie-hero-banner.svg" alt="writie — Professor-Grade Scholarly Research & Multi-Environment AI Skills Suite" width="100%">

  <br/>

  <p>
    <a href="https://writie-tools.vercel.app">
      <img src="./docs/assets/badge-live-web.svg" alt="Interactive 3D Showcase — writie" height="46">
    </a>
    &nbsp;
    <a href="./INSTALL.md">
      <img src="./docs/assets/badge-spec.svg" alt="Cross-Agent · 0 Paid API Keys" height="46">
    </a>
  </p>

  <p>
    <a href="https://github.com/qiuuuz/writie/actions/workflows/ci.yml">
      <img src="https://github.com/qiuuuz/writie/actions/workflows/ci.yml/badge.svg" alt="writie CI">
    </a>
    <a href="./LICENSE">
      <img src="https://img.shields.io/badge/License-MIT-black.svg" alt="License: MIT">
    </a>
    <img src="https://img.shields.io/badge/Skills-14_Specialists-black.svg" alt="14 Specialist Skills">
    <img src="https://img.shields.io/badge/MCP-Mendeley_+_Zotero_JSON-black.svg" alt="Mendeley + Zotero JSON MCP">
    <img src="https://img.shields.io/badge/Paid_API_Keys-0-black.svg" alt="Zero Paid API Keys">
  </p>

  <p>
    <a href="https://writie-tools.vercel.app"><strong>Live 3D Web Showcase</strong></a>
    &nbsp;·&nbsp;
    <a href="#quick-install"><strong>Quick Install</strong></a>
    &nbsp;·&nbsp;
    <a href="#the-14-specialist-skills-writie-v41"><strong>14 Specialist Skills (v4.1)</strong></a>
    &nbsp;·&nbsp;
    <a href="#bahasa-indonesia"><strong>Bahasa Indonesia</strong></a>
    &nbsp;·&nbsp;
    <a href="./INSTALL.md"><strong>Full Setup Guide</strong></a>
  </p>

</div>

---

## Why `writie`? (Standard AI vs. `writie v4.1`)

| Academic Dimension | Standard AI Prompting | **`writie v4.1` Research Lab** |
| :--- | :--- | :--- |
| **Citations & DOIs** | Frequently hallucinates fake papers & DOIs | **100% real verified DOIs** via OpenAlex, Crossref (+ Retraction Watch), PubMed, arXiv, & **Mendeley JSON MCP** |
| **Empirical Data** | Invents fake survey respondents & statistics | **Real-Data-First Gate** — stops & asks for real user data or pulls official **World Bank / BPS** time-series |
| **Word `.docx` Styling** | Blue `#2F5496` headings, Calibri leaks, boxed colored tables | **100% `#000000` pure black**, 4-slot `Times New Roman`, & monochrome **Tabel Terbuka** (`booktabs`) |
| **Turnitin / Originality** | Copies textbook clichés & triggers red similarity blocks | **Free Pre-Turnitin Shield** (`--strict-originality --web-check`): 42 ID/EN boilerplate patterns + live OpenAlex/Wikipedia 6-gram check + **Auto-Rewrite Loop** |
| **Prose & Statistics** | *"Di era digital yang pesat..."*, bullet dumps, unverified $p$-values | Dense analytical prose + deterministic **`statcheck`** $p$-value recomputation ($t, F, r, \chi^2, Z$) & `600 DPI` plots |
| **Zero-Setup & Privacy** | Needs paid APIs or external SaaS | **0 paid API keys**, pure Python 3 stdlib + zero-dep Node MCP, & **non-destructive** (`_clean.docx`) |

> **Need your campus or OJS journal template?** Open a [**Request Template Kampus / Jurnal**](https://github.com/qiuuuz/writie/issues/new?template=template-request.yml) issue — contributions & PRs are welcome!

---

## Interactive 3D Web Showcase

> **Live Preview URL:** [`https://writie-tools.vercel.app`](https://writie-tools.vercel.app)

<div align="center">
  <a href="https://writie-tools.vercel.app">
    <img src="./docs/assets/writie-web-preview.jpg" alt="writie — Interactive 3D Web Showcase (Three.js + GSAP ScrollTrigger)" width="100%">
  </a>
  <p><em>White-and-black Swiss Helvetica glassmorphism framing interactive Three.js 3D artifacts — scroll from the open scholarly codex onto the miniature research library desk.</em></p>
</div>

---

## Architecture & Workflow

**writie** transforms any AI coding agent (Antigravity, Claude Code, Codex, Cursor, OpenCode) into a **Principal Investigator's Research Lab** — enforcing **100% real verified citations**, **recomputed statistical consistency**, and **clean multi-environment publishing** across Word (`.docx`), Quarto/Pandoc (`.qmd`), LaTeX (`.tex`), and Typst (`.typ`).

<div align="center">
  <img src="./docs/assets/writie-architecture.svg" alt="writie 6-Skill Multi-Environment Pipeline Architecture" width="100%">
</div>

---

## Quick Install

### Option A — Via Skills CLI (Requires Node.js >= 22.20)

```bash
npx skills add qiuuuz/writie --all --global --copy
```

### Option B — Zero Node.js / Fix `'npx' is not recognized` (One-Line Installer!)

If a user's laptop does **not** have Node.js installed (`'npx' is not recognized`), run directly in **Windows PowerShell** or **macOS/Linux Terminal**:

```powershell
# Windows PowerShell (No Node.js or Git needed!)
irm https://raw.githubusercontent.com/qiuuuz/writie/main/install.ps1 | iex
```

```bash
# macOS / Linux (No Node.js needed!)
curl -fsSL https://raw.githubusercontent.com/qiuuuz/writie/main/install.sh | bash
```

### Install a single specialist skill (Node.js)

```bash
npx skills add qiuuuz/writie --skill literature-intelligence --agent '*' --global --copy -y
```

### Install from a local clone or as a Native Plugin

```bash
# Local clone via Vercel Skills CLI (Node.js >= 22.20)
npx skills add . --all --global --copy
```

- **Native Plugin (`plugin.json`):** Drop this repository into `.agents/plugins/writie/` or register [`plugin.json`](./plugin.json) directly.
- **Standalone Manual Upload (`dist/*.zip`):** Upload any archive from [`dist/`](./dist) to web-based skill hosts. See [`INSTALL.md`](./INSTALL.md) for optional local compilers (Pandoc, Quarto, TinyTeX, LibreOffice, Typst).

### Uninstall (Safe — Leaves Other Skills Untouched)

```bash
# Via Skills CLI (Node.js)
npx skills remove --global karya-ilmiah-router literature-intelligence profesor-research-mentor skripsi-tesis-disertasi jurnal-prosiding-publikasi hibah-pkm-proposal makalah-buku-kebijakan presentasi-sidang-poster olah-data-riset paten-hki-komersialisasi beasiswa-karir-akademik -y
```

```powershell
# Zero Node.js — Windows PowerShell
irm https://raw.githubusercontent.com/qiuuuz/writie/main/uninstall.ps1 | iex
```

```bash
# Zero Node.js — macOS / Linux
curl -fsSL https://raw.githubusercontent.com/qiuuuz/writie/main/uninstall.sh | bash
```

---

## The 14 Specialist Skills (writie v4.1)

| # | Skill ID | Focus & Academic Scope | Bundled Zero-Dep CLI |
| :-: | :--- | :--- | :--- |
| **01** | [`karya-ilmiah-router`](./skills/karya-ilmiah-router/SKILL.md) | **Orchestrator, Env Doctor & Unified Scorecard** — detects local compilers, enforces Real-Data-First gate, routes all 14 workflows, & runs 0–100 editorial desk check | `env_doctor.py`, `writie_check.py` |
| **02** | [`literature-intelligence`](./skills/literature-intelligence/SKILL.md) | **Real Citations, Anti-Predator DOAJ, World Bank & PRISMA SLR** — OpenAlex (ID/DOAJ), Crossref (+ Retraction Watch), `journal-check`, PubMed, arXiv, World Bank WDI, Mendeley/Zotero `.ris` -> `.bib`, & recency check | `scholar_cli.py` |
| **03** | [`profesor-research-mentor`](./skills/profesor-research-mentor/SKILL.md) | **PI Mentor, Figures & Q1/Defense Reviewer** — sharpens research gaps & KKNI 6/8/9 novelty, designs rigorous methods, enforces `600 DPI` Okabe-Ito plots, & recomputes $p$-values ($t, F, r, \chi^2, Z$) | `stat_and_consistency_check.py`, `academic_sloplint.py` |
| **04** | [`skripsi-tesis-disertasi`](./skills/skripsi-tesis-disertasi/SKILL.md) | **Undergraduate Skripsi (S1), Master's Tesis (S2), & Doctoral Disertasi (S3)** — Proposals through Final Defense across Word OOXML, Quarto, LaTeX, & Typst (incl. Law & Islamic Studies modules) | `academic_sloplint.py`, `audit_docx.py` |
| **05** | [`jurnal-prosiding-publikasi`](./skills/jurnal-prosiding-publikasi/SKILL.md) | **SINTA 1–6 / OJS, Scopus Q1–Q4 Journals & IEEE/ACM/Springer Proceedings** — manuscripts, thesis-to-paper conversion (6-gram overlap guard), Cover Letters, Highlights, CRediT, & R&R Matrices | `academic_sloplint.py`, `audit_docx.py` |
| **06** | [`hibah-pkm-proposal`](./skills/hibah-pkm-proposal/SKILL.md) | **Competitive Grants & Student PKM** — DRTPM BIMA Kemdiktisaintek, BRIN/RIIM LPDP, & PKM Belmawa/PIMNAS (TRL/TKT 1–9, Roadmaps, SBM Budgets, anti-disqualification gates) | `academic_sloplint.py`, `audit_docx.py` |
| **07** | [`makalah-buku-kebijakan`](./skills/makalah-buku-kebijakan/SKILL.md) | **Course Papers, Field/Lab Reports, ISBN Books & Policy** — *Makalah Kuliah*, *Laporan KP/Magang/Praktikum* (normal mode), *Buku Monograf/Referensi/Ajar ISBN*, *Policy Brief*, & *Naskah Akademik RUU/Raperda* | `academic_sloplint.py`, `audit_docx.py` |
| **08** | [`presentasi-sidang-poster`](./skills/presentasi-sidang-poster/SKILL.md) | **Defense Decks, Conference Slides & A0/A1 Posters** — Sempro/Semhas/Sidang/Promosi Doktor `.pptx`, LaTeX Beamer, Quarto Reveal.js, speaker notes, & anti-wall-of-text slide audit | `audit_pptx.py` |
| **09** | [`olah-data-riset`](./skills/olah-data-riset/SKILL.md) | **Reproducible Research Data Analysis** — CSV/XLSX profiling, Cronbach's $\alpha$ reliability, assumptions, $t$/ANOVA/regression/non-parametric tests, qualitative coding, & APA/Tabel Terbuka export | `data_profiler.py` |
| **10** | [`paten-hki-komersialisasi`](./skills/paten-hki-komersialisasi/SKILL.md) | **DJKI Patents, Simple Patents & HKI** — *Spesifikasi & Klaim Paten / Paten Sederhana DJKI*, *Hak Cipta* software/buku, *Desain Industri*, & *Prior-Art Search* | `academic_sloplint.py`, `audit_docx.py` |
| **11** | [`beasiswa-karir-akademik`](./skills/beasiswa-karir-akademik/SKILL.md) | **Scholarships, Supervisor LoA & Academic CV** — LPDP, BPI, Chevening, Fulbright, DAAD, MEXT, AAS essays, Study Plans, Cold-Outreach LoA emails, & LaTeX/Word Academic CVs | `academic_sloplint.py`, `audit_docx.py` |
| **12** | [`etik-instrumen-riset`](./skills/etik-instrumen-riset/SKILL.md) | **KEPK/IRB Ethics, Instruments & Expert Validation** — Ethical Clearance protocol, PSP & *Informed Consent*, *Kisi-Kisi & Kuesioner Likert*, Interview Guides, & **Aiken's $V$ / I-CVI** validation | `aiken_v_calculator.py`, `academic_sloplint.py` |
| **13** | [`tridharma-rps-publik`](./skills/tridharma-rps-publik/SKILL.md) | **OBE RPS & Public Science Communication** — Permendikbudristek 53/2023 OBE RPS (CPL–CPMK–IKU 7 rubrics), *The Conversation* / national media op-eds, & Tridharma/BKD narratives | `academic_sloplint.py`, `audit_docx.py` |
| **14** | [`pengabdian-kkn-mitra`](./skills/pengabdian-kkn-mitra/SKILL.md) | **Community Service (PkM DRTPM), KKN Tematik & Pengabdian SINTA** — *Analisis Situasi Mitra*, IPTEKS transfer matrix, Pre/Post-test partner metrics, *Surat Kesediaan Mitra*, & SINTA PkM journals | `academic_sloplint.py`, `audit_docx.py` |

> **Starter Templates Vault ([`templates/`](./templates/README.md)):** Includes ready-to-use pure-black `Times New Roman` `.docx` templates (`skripsi-indonesia-4433.docx`, `pkm-belmawa-4333.docx`, `buku-unesco-b5.docx`, `jurnal-2kolom-ojs.docx`), LaTeX starters (`IEEEtran`, `elsarticle`, `llncs`), and a Quarto Thesis Book starter!

---

## Deterministic Verification CLIs (Pure Python 3 Stdlib)

Every bundled verifier runs out of the box on Windows, macOS, and Linux with **zero `pip install` dependencies** and **zero paid API keys**:

```bash
# 1. Probe local compilers (Pandoc, Quarto, TeX, LibreOffice) & scholarly API status
python skills/karya-ilmiah-router/scripts/env_doctor.py

# 2. Search real papers, fetch World Bank / BPS official Indonesian statistics & verify DOIs
python skills/literature-intelligence/scripts/scholar_cli.py search "kepatuhan pajak UMKM" --indonesia --limit 5
python skills/literature-intelligence/scripts/scholar_cli.py worldbank --country IDN --indicator SL.UEM.TOTL.ZS --years 8
python skills/literature-intelligence/scripts/scholar_cli.py verify-doi 10.1038/s41586-021-03819-2
python skills/literature-intelligence/scripts/scholar_cli.py fetch-bib 10.1038/s41586-021-03819-2 --out references/references.bib

# 3. Recompute two-tailed p-values from reported t, F, r, chi2, Z statistics (statcheck-style)
python skills/profesor-research-mentor/scripts/stat_and_consistency_check.py manuscript/bab4.docx

# 4. Enforce 100% #000000 black ink, 4-slot Times New Roman, Tabel Terbuka & zero AI-slop clichés
python skills/skripsi-tesis-disertasi/scripts/academic_sloplint.py submission/skripsi-final.docx --fix-docx --open-tables
python skills/skripsi-tesis-disertasi/scripts/audit_docx.py submission/skripsi-final.docx
```

---

## Mendeley & Zotero JSON MCP Server (`writie-mendeley-json`)

`writie` ships with a **zero-dependency Node.js MCP Server** ([`mcp/mendeley-json-mcp.mjs`](./mcp/mendeley-json-mcp.mjs) & [`mcp_config.json`](./mcp_config.json)) so your AI agent can query, cite, and audit your real **Mendeley** or **Zotero** references directly via JSON:

- **Mode 1 — Local Mendeley / Zotero CSL-JSON (Recommended, Zero API Key):** Export via **File → Export → CSL JSON (`*.json`)** (or Zotero **Better BibTeX JSON**), then set `MENDELEY_JSON_PATH` / `ZOTERO_JSON_PATH`. Works 100% offline.
- **Mode 2 — Mendeley Cloud REST API JSON (Optional):** Set `MENDELEY_ACCESS_TOKEN` to query `https://api.mendeley.com/documents` directly.
- **Auto-Chat Activation & ChatGPT Web Pack:** `install.ps1` / `install.sh` automatically register a lightweight (`~180`-token, academic-only) trigger in Global Rules (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `writie.mdc`) with zero interference on coding tasks. For **ChatGPT Web / Claude Web**, paste [`platform-packs/CHATGPT_CUSTOM_INSTRUCTIONS.md`](./platform-packs/CHATGPT_CUSTOM_INSTRUCTIONS.md) once!
- **One-Command Autopilot & Anti-Predator Check:** Run `python scripts/writie_autopilot.py draft.docx --mode publication` or `python skills/literature-intelligence/scripts/scholar_cli.py journal-check "<ISSN or Journal>"`.

---

## Bahasa Indonesia

<img src="./docs/assets/writie-lockup.svg" alt="writie" height="64">

**writie** adalah ekosistem **Agent Skills & Plugin Lintas-Platform** sekelas laboratorium riset Profesor (*Guru Besar / Principal Investigator*) yang memadukan **pencarian referensi nyata bebas halusinasi**, **bimbingan metodologi & simulasi sidang/reviewer Q1**, **audit statistik otomatis**, serta **produksi naskah lintas-environment** (**Word `.docx`, Quarto/Pandoc, LaTeX, dan Typst**).

### Lima Environment Ilmiah Terpadu
1. **Real Literature & Retraction Lab:** Terhubung langsung ke **OpenAlex** (mendukung filter riset Indonesia & DOAJ), **Crossref + Retraction Watch** (mendeteksi paper yang ditarik/*retracted*), **Europe PMC/PubMed**, dan **arXiv**, serta mengunduh `BibTeX (.bib)` & `CSL-JSON` resmi via DOI untuk Zotero/Mendeley.
2. **Quarto & Pandoc Single-Source:** Cukup tulis 1 naskah `.qmd` dengan kunci sitasi `[@penulis2024]` + `references.bib` + file `.csl` Zotero, lalu kompilasi otomatis ke `.docx`, `.pdf`, atau `.tex`.
3. **Word / OOXML Presisi Kampus & OJS:** Mengatur 4 slot font XML agar bebas bocor *Calibri*, transisi halaman Romawi (`i, ii`) ke Arab (`1, 2`), nomor halaman tengah-bawah di awal Bab, format 2 kolom OJS (termasuk profil template *POTENSIA* & *Jurnal Amplifier*), serta **Tabel Terbuka**.
4. **Native LaTeX & Typst:** Mendukung penuh kelas internasional (`IEEEtran`, `acmart`, `llncs`, `elsarticle`, `sn-jnl`), bundel siap unggah Overleaf, dan kompilasi cepat Typst.
5. **Grafik Publikasi 600 DPI & Statcheck:** Preset grafik palet **Okabe-Ito** tajam di cetak hitam-putih serta hitung ulang otomatis nilai $p$ dari statistik $t, F, r, \chi^2,$ dan $Z$.

### Struktur Repositori & Deploy Web 3D

```text
writie-skills/
├── plugin.json                        # Manifest Plugin Native (writie v4.0)
├── mcp_config.json                    # Konfigurasi MCP Server Mendeley JSON
├── mcp/                               # Zero-dep Mendeley CSL-JSON & Cloud MCP Server
├── skills/                            # 13 Skill Spesialis + references/ + scripts/
├── templates/                         # Starter Templates (.docx, LaTeX, Quarto)
├── dist/                              # 13 Arsip .zip mandiri siap unggah
├── docs/assets/                       # SVG kinetik/arsitektural & screenshot web
├── writie-web/                        # Website promosi 3D statis (Three.js + GSAP)
└── scripts/package-dist.ps1           # Validator tautan & pembuat ulang dist/*.zip
```

- **Menjalankan Web 3D secara lokal:** `node writie-web/server.mjs` → buka `http://localhost:4173`.
- **Live Web 3D Showcase:** [`https://writie-tools.vercel.app`](https://writie-tools.vercel.app) (panduan deploy di [`writie-web/README.md`](./writie-web/README.md)).
