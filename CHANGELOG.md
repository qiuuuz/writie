# Changelog

All notable changes to **writie** are documented here.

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
