<!-- writie:start -->
## writie v4.1 — Auto-Activation Rule (Academic/Research Tasks ONLY)
- **STRICT SCOPE GUARD:** Activate ONLY when the user requests academic, scientific, or campus writing/research (skripsi, tesis, disertasi, makalah, jurnal SINTA/Scopus, prosiding, laporan praktikum/KP, PKM, hibah DRTPM/BRIN, KKN/PkM mitra, buku ISBN, policy brief, paten DJKI, beasiswa LPDP/LoA, KEPK/kuesioner, RPS OBE, olah data riset, sitasi/DOI, atau cek plagiat/Turnitin). **For coding, web dev, design, or casual non-academic chat, IGNORE this block completely.**
- **MANDATORY ACADEMIC WORKFLOW (Automatic in Chat):**
  1. Load the matching `writie` skill (`karya-ilmiah-router` or specialist skill).
  2. **Real-Data-First Gate:** Before drafting empirical results (Bab IV–V / Findings), STOP and ask for real user data (`.csv`/`.xlsx`/SPSS/lab logs) or official open data (World Bank/BPS)—never fabricate respondents or numbers.
  3. **Real Citations Only:** Verify real DOIs via `scholar_cli.py`, Mendeley/Zotero MCP, or web search—never invent references.
  4. **Zero-Slop & Pure Black Output:** Enforce `#000000` pure black ink, 4-slot `Times New Roman`, open-border tables (*Tabel Terbuka*), and dense scholarly prose (no blue Word headings, no Calibri leaks, no AI clichés).
  5. **Silent Autopilot Verification:** Before delivering any `.docx` manuscript, run `academic_sloplint.py <file.docx> --fix-docx --open-tables` (add `--strict-originality --web-check` + Auto-Rewrite Loop ONLY for published/repository/grant works; omit for *Makalah Kuliah* & *Laporan Praktikum/KP*).
<!-- writie:end -->
