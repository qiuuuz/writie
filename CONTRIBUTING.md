# Contributing to writie

Thank you for helping make **writie** the best open-source scholarly research suite for students, lecturers, and researchers!

## High-Impact Ways to Contribute

1. **Add a Campus / OJS Journal Template (`templates/`)**
   - Contribute clean, pure-black (`#000000`) `Times New Roman` `.docx`, `.tex`, or `.qmd` starter templates for Indonesian universities (Skripsi/Tesis/Disertasi) or SINTA/Scopus journals.
   - Open an issue using the **Request Template Kampus / Jurnal** form or submit a PR directly.
2. **Expand the Turnitin Boilerplate Bank**
   - Know a recurring textbook definition in Indonesian or English that frequently triggers red Turnitin blocks? Submit a regex pattern + explanation in `academic_sloplint.py` (and sync across skills).
3. **Improve Citation Styles & Domain Modules**
   - Add domain guides (e.g., Medical/CONSORT, Architecture, Islamic Economics, Constitutional Law) inside `skills/<skill>/references/`.
4. **Report Bugs or False Positives**
   - Open a Bug Report issue with a short anonymized snippet so we can fix it quickly.

## Development & Validation Rules

Before opening a Pull Request:
- Keep all Python scripts **100% Python 3 standard library** (zero third-party `pip` dependencies) and all MCP scripts **zero-dependency Node.js**.
- Never add paid API keys or non-allowlisted network endpoints.
- Keep `.docx` sanitation strictly non-destructive (always write `<stem>_clean.docx`, never overwrite in-place).
- Validate all skills and rebuild `.zip` packages:
  ```powershell
  powershell -ExecutionPolicy Bypass -File scripts/package-dist.ps1
  ```
- Test the Mendeley JSON MCP server locally:
  ```bash
  node mcp/mendeley-json-mcp.mjs < test-payload.jsonl
  ```
