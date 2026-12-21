# Changelog

All notable changes to **writie** are documented here.

## [4.1.0] - 2026-12-21

### Added
- **Zero-Friction Auto-Chat Activation (~180-Token Global Rule + Post-Write Guard Hook + ChatGPT Pack):**
  - `rules/WRITIE-GLOBAL-TRIGGER.md`: Lightweight (~180-token) academic-only trigger automatically injected by `install.ps1`/`install.sh` into detected Global Rules (`GEMINI.md`, `CLAUDE.md`, `AGENTS.md`, `.cursor/rules/writie.mdc`) with strict non-academic bypass (0% interference with coding/general chat) and clean removal in `uninstall.ps1`/`uninstall.sh`.
  - `hooks/writie_auto_guard.py`: Silent Post-Write guard hook checking `.docx` files only (ignores `.js`/`.ts`/`.py`/`.html`/`.css`).
  - `platform-packs/CHATGPT_CUSTOM_INSTRUCTIONS.md`: Ready-to-paste `<1,500`-character Custom Instructions for ChatGPT Web & Claude Web.
  - `scripts/writie_autopilot.py`: One-command unified autopilot running Sloplint + Pre-Turnitin + `audit_docx` + `statcheck` + `audit-bib` + `recency-check` into a 0–100 Editorial Scorecard.
- **Skill #14 `pengabdian-kkn-mitra`:** Dedicated specialist skill for Indonesian Community Service (*PkM DRTPM BIMA*, *KKN Tematik Berdampak*, *Laporan KKN*, *Surat Kesediaan Mitra*, & *Jurnal Pengabdian SINTA*).
- **Predatory Journal & Indexing Guard (`scholar_cli.py journal-check`):** Live zero-API credibility check via **DOAJ API** + **OpenAlex Sources API** (ISSN, APC, publisher, h-index, works count).
- **Hybrid Mendeley + Zotero JSON MCP Server (`v1.1.0`):** `mcp/mendeley-json-mcp.mjs` now auto-detects both Mendeley CSL-JSON and Zotero CSL-JSON / Better BibTeX JSON exports.
- **Bilingual Indonesian + English Natural Chat Triggers** added to `karya-ilmiah-router/SKILL.md`.

## [4.0.0] - 2026-12-19

### Added
- **13 Full-Lifecycle Academic Specialist Skills** (expanded from 11):
  - `etik-instrumen-riset` — KEPK/IRB Ethical Clearance, PSP & Informed Consent, Likert Kisi-Kisi, Interview Guides, and zero-dependency `aiken_v_calculator.py` (Aiken's $V$ & I-CVI).
  - `tridharma-rps-publik` — Permendikbudristek 53/2023 OBE RPS (CPL–CPMK–IKU 7 rubrics), popular-science op-eds, and Tridharma/BKD portfolios.
- **Hybrid Mendeley JSON MCP Server (`writie-mendeley-json`)**:
  - Zero-dependency Node.js JSON-RPC 2.0 `stdio` MCP server (`mcp/mendeley-json-mcp.mjs` + `mcp_config.json`) supporting offline Mendeley CSL-JSON exports (zero API key) and optional Mendeley Cloud REST API (`MENDELEY_ACCESS_TOKEN`).
  - 5 live tools: `mendeley_status`, `mendeley_search`, `mendeley_get_citation` (`apa7` / `bibtex` / `csl-json`), `mendeley_add_from_doi`, and `mendeley_recency_audit`.
- **3-Layer Free Pre-Turnitin Originality Shield (`--strict-originality --web-check`)**:
  - Expanded **42-pattern Indonesian & English Turnitin Boilerplate Bank** (Sugiyono, Ghozali, Arikunto, Moleong, Creswell, Likert, Slovin, classical assumption tests, triangulasi, and EN methodology clichés).
  - **Free `--web-check`** sampling substantive sentences against **OpenAlex scholarly abstracts** and **Wikipedia (ID/EN)** with strict HTTPS host allowlist and zero API keys.
  - **Mandatory Auto-Rewrite Loop** for publication/repository/grant works (while keeping *Makalah Kuliah* & *Laporan Praktikum/KP* in normal academic mode).
- **Real-Data-First Interactive Research Gate**: AI stops and asks for real user data before drafting empirical results (Paths A: user data, B: official open secondary data/SLR, C: Proposal Bab I–III + Instruments).
- **Starter Templates Vault (`templates/`)**: 4 pure-black `#000000` 4-slot `Times New Roman` `.docx` templates (`skripsi-indonesia-4433.docx`, `pkm-belmawa-4333.docx`, `buku-unesco-b5.docx`, `jurnal-2kolom-ojs.docx`), plus LaTeX (`IEEEtran`, `elsarticle`, `llncs`) and Quarto Thesis starters.
- **Unified Editorial Scorecard (`writie_check.py`)** and **Mendeley/Zotero RIS-to-BibTeX + 80% 10-Year Recency Checker** in `scholar_cli.py`.

### Security & Hardening
- Non-destructive `academic_sloplint.py --fix-docx` always writes `<stem>_clean.docx` (never overwrites original user files in-place).
- Enforced strict HTTPS allowlists across all network scripts (`scholar_cli.py`, `academic_sloplint.py`, `mendeley-json-mcp.mjs`).

## [3.0.0] - 2026-12-17
- Expanded to 11 specialist skills (added `presentasi-sidang-poster`, `olah-data-riset`, `paten-hki-komersialisasi`, `beasiswa-karir-akademik`).
- Added Law & Islamic Studies modules (`law-and-islamic-studies.md`).
- Hardened Snyk & Socket security compliance across all bundled scripts.

## [2.0.0] - 2026-12-02
- Rebranded to **writie** with 6 core specialist skills, zero-dependency Python CLIs, zero-Node installers (`install.ps1` / `install.sh`), and interactive Three.js 3D showcase (`writie-web/`).
