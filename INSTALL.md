# Installation & Environment Setup Guide

## English

### 1. Install the Skill Suite

#### Option A: Install all 6 skills via Vercel Skills CLI (Cross-Agent)
From GitHub:
```bash
npx skills add qiuuuz/writie --all --global --copy
```
From a local clone of this repository:
```bash
npx skills add . --all --global --copy
```
*(Requires Node.js 22.20+. If Windows says `'npx' is not recognized`, either install Node.js via `winget install OpenJS.NodeJS.LTS` and reopen your terminal, OR use Option A2 below with zero Node.js!)*

#### Option A2: Zero-Node.js One-Line Installer (Windows PowerShell & macOS/Linux)
No Node.js, npm, or Git required—installs directly into `~/.agents/skills` and detected AI agents (Antigravity, Claude Code, Cursor, Codex):

```powershell
# Windows PowerShell
irm https://raw.githubusercontent.com/qiuuuz/writie/main/install.ps1 | iex
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/qiuuuz/writie/main/install.sh | bash
```

#### Option B: Install a single specialist skill
```bash
npx skills add qiuuuz/writie --skill literature-intelligence --agent '*' --global --copy -y
```
Available skill IDs:
- `karya-ilmiah-router`
- `literature-intelligence`
- `profesor-research-mentor`
- `skripsi-tesis-disertasi`
- `jurnal-prosiding-publikasi`
- `hibah-pkm-proposal`

#### Option C: Native Plugin (`plugin.json`) or Standalone `.zip` Upload
- **Native Plugin:** Hosts supporting `plugin.json` (such as Antigravity Plugins) can load the repository directory directly under `.agents/plugins/profesor-karya-ilmiah-suite/` or register it in `plugins.json`.
- **Manual Upload:** Upload any standalone archive from `dist/<skill-id>.zip` to platforms with web-based skill uploaders.

### 2. Optional Local Authoring Toolchains (Recommended for Full Power)

All bundled verification & literature scripts (`env_doctor.py`, `scholar_cli.py`, `stat_and_consistency_check.py`, `audit_docx.py`) use **only the Python 3 standard library**—they run out of the box on Windows, macOS, and Linux with **zero `pip` packages**.

To unlock local document compilation and visual page inspection, install whichever environments match your workflow:
- **Python 3.10+** + `pip install python-docx matplotlib scipy pandas pypdfium2` (for programmatic `.docx` generation, 600 DPI charts, and PDF page rasterization)
- **Quarto** (`https://quarto.org`) or **Pandoc** (`https://pandoc.org`) — compiles `.qmd`/`.md` + `references.bib` + `.csl` to `.docx`, `.pdf`, and `.tex`
- **TeX Live / MiKTeX / TinyTeX** (`quarto install tinytex`) — compiles LaTeX journals & proceedings (`IEEEtran`, `acmart`, `elsarticle`, `llncs`)
- **LibreOffice** (`soffice`) — renders `.docx` to PDF headlessly for visual layout inspection
- **Typst** (`https://typst.app`) — fast modern alternative PDF typesetter

Run the Environment Doctor anytime to verify what your machine currently detects:
```bash
python skills/karya-ilmiah-router/scripts/env_doctor.py
```

### 3. Uninstalling `writie`

- **Via Skills CLI (Node.js):**
  ```bash
  # Interactive selector
  npx skills remove --global

  # Or remove all 6 writie skills directly
  npx skills remove --global karya-ilmiah-router literature-intelligence profesor-research-mentor skripsi-tesis-disertasi jurnal-prosiding-publikasi hibah-pkm-proposal -y
  ```
- **Without Node.js (PowerShell / Bash):**
  ```powershell
  # Windows PowerShell
  irm https://raw.githubusercontent.com/qiuuuz/writie/main/uninstall.ps1 | iex
  ```
  ```bash
  # macOS / Linux
  curl -fsSL https://raw.githubusercontent.com/qiuuuz/writie/main/uninstall.sh | bash
  ```

---

## Bahasa Indonesia

### 1. Cara Memasang Paket Skill

#### Opsi A: Pasang ke-6 skill sekaligus ke semua AI Agent
Dari GitHub:
```bash
npx skills add qiuuuz/writie --all --global --copy
```
Dari folder lokal repositori ini:
```bash
npx skills add . --all --global --copy
```
*(Memerlukan Node.js 22.20+. Hapus `--global` jika hanya ingin memasang di satu folder proyek.)*

#### Opsi B: Pasang satu skill tertentu saja
```bash
npx skills add . --skill skripsi-tesis-disertasi --agent '*' --global --copy -y
```
Daftar ID skill: `karya-ilmiah-router`, `literature-intelligence`, `profesor-research-mentor`, `skripsi-tesis-disertasi`, `jurnal-prosiding-publikasi`, `hibah-pkm-proposal`.

#### Opsi C: Plugin Native (`plugin.json`) atau Unggah Manual `dist/*.zip`
- **Plugin Native:** Repositori ini sudah menyertakan `plugin.json` di *root*, sehingga bisa langsung dipasang sebagai satu kesatuan plugin pada agent yang mendukung sistem plugin seperti Antigravity.
- **Unggah Manual:** Gunakan file `.zip` mandiri di folder `dist/` untuk platform AI yang memakai fitur *upload skill* manual.

### 2. Toolchain Lokal Opsional (Agar Eksekusi Maksimal)

Seluruh skrip CLI bawaan (`env_doctor.py`, `scholar_cli.py`, `stat_and_consistency_check.py`, `audit_docx.py`) ditulis murni memakai **Python 3 standard library** tanpa perlu `pip install` maupun API key berbayar.

Untuk mengaktifkan kompilasi dokumen & inspeksi visual halaman secara lokal, Anda dapat memasang *tools* sesuai kebutuhan:
- **Python 3.10+** + `pip install python-docx matplotlib scipy pandas pypdfium2` (pembuatan `.docx` terprogram, grafik ilmiah `600 DPI`, dan cek halaman PDF)
- **Quarto** atau **Pandoc** (kompilasi naskah `.qmd`/`.md` + `references.bib` + gaya sitasi `.csl` Zotero otomatis menjadi `.docx`, `.pdf`, atau `.tex`)
- **TinyTeX / TeX Live / MiKTeX** (`quarto install tinytex`) untuk kompilasi LaTeX jurnal Q1 & prosiding IEEE/ACM/Springer
- **LibreOffice** (`soffice`) untuk me-render `.docx` ke PDF guna pengecekan tata letak visual per halaman
- **Typst** untuk *typesetting* PDF ilmiah modern super cepat

Cek kesiapan *environment* komputer Anda kapan saja dengan menjalankan:
```bash
python skills/karya-ilmiah-router/scripts/env_doctor.py
```
