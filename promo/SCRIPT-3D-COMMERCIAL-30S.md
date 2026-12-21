# Production Script & 3D Technical Blueprint — `writie v4.0` (30s Portrait 3D Commercial)

> **Format:** `1080 × 1920` (9:16 Portrait · TikTok / Reels / Shorts / X)  
> **Durasi:** Tepat `30.00 detik` (`1.800 frame` @ `60 FPS`)  
> **Gaya Visual:** **Bright Apple Studio 3D + Frosted Glass UI** — 100% terang (`#F5F5F7`), monokrom bersih tanpa *AI-slop color*; hanya objek 3D (`ancient-book.glb` & `retro-library.glb`) dan indikator status mikro (`PASS`/`FAIL`) yang membawa warna.  
> **Pipeline Kompatibel:** Blender (Cycles/EEVEE) + After Effects · Cinema 4D + AE · Three.js + GSAP.

---

## 1. Spesifikasi 3D Studio, Kamera & Lighting

### A. Aset 3D & Brand yang Dipakai
- **Hero Object 01:** `writie-web/assets/models/ancient-book.glb` (buku kuno terbuka)
- **Hero Object 02:** `writie-web/assets/models/retro-library.glb` (diorama perpustakaan mini & meja kerja)
- **Logo & Tipografi:** `writie-web/assets/logo-writie.svg` · Font `Helvetica Neue` / `Helvetica` (Bold `-0.035em` tracking, Regular) + `JetBrains Mono` / `SF Mono` untuk terminal/DOI.

### B. Setup Studio Terang (Bright Apple Cyclorama)
- **Background / Floor:** Infinite seamless studio backdrop warna `#F5F5F7` (matte roughness `0.85`) dengan **Shadow Catcher** lembut agar buku & perpustakaan 3D punya bayangan kontak alami tanpa lantai abu-abu kotor.
- **3-Point Softbox Lighting:**
  - **Key Light:** Area Light besar (softbox) kanan-atas `45°`, suhu `5600K`, intensitas lembut (no harsh specular clipping).
  - **Fill Light:** Area Light kiri-depan `6200K`, `40%` daya Key Light untuk mengangkat sisi bayangan tetap terang.
  - **Rim Light:** Back-top strip light `5200K` untuk memberi garis cahaya bersih di tepi sampul buku 3D & rak perpustakaan.
- **Apple Frosted Glass Shader (untuk panel UI 3D/2.5D):**
  - `Base Color`: `#FFFFFF` · `Transmission`: `0.88` · `IOR`: `1.45` · `Roughness`: `0.18` · `Bevel Edge`: `2mm` dengan *inner specular highlight* tipis `1.5px`.

### C. Safe Zone Portrait (`1080 × 1920`)
- Semua teks & kartu UI wajib berada di dalam area aman: **`X: 90–990 px`**, **`Y: 220–1600 px`** (aman dari tombol Like/Comment/Caption TikTok & Reels).

---

## 2. Director's Script Frame-by-Frame (`00:00` – `00:30` · 1.800 Frames)

### SHOT 01 · `00:00 – 00:04.5` (Frame `0 – 270`) — **THE HOOK (Macro 3D + Problem Morph)**
- **Kamera & Lensa:** `85mm` Macro (`f/2.2` shallow DOF). Kamera mulai *close-up* meluncur pelan menyusuri halaman terbuka `ancient-book.glb` yang melayang di ruang putih terang `#F5F5F7`.
- **Animasi 3D & UI:**
  - `00:00.3`: Teks *masked line-by-line reveal* naik dari balik *clip-mask*: **"Karya ilmiah dari AI?"** → `00:00.9`: **"Biasanya berantakan."**
  - `00:01.3`: Panel kaca *frosted glass* 3D masuk miring halus (`rotateY: 14° → 0°`) menampilkan 3 masalah klasik: `• Heading biru Calibri`, `• DOI dikarang memori`, `• Turnitin merah 46%`.
  - `00:03.2`: **Light-Sweep Wipe** (sapuan cahaya vertikal tajam) menyapu kartu kaca → seluruh teks biru/merah langsung berubah jadi **hitam pekat `#000000` Times New Roman** dengan titik hijau `PASS`.
  - `00:04.1`: **Match-Cut Whip-Zoom** cepat (`cubic-bezier(0.85, 0, 0.15, 1)` + *motion blur*) menarik kamera mundur ke Shot 02.
- **Voiceover (ID, ~11 kata):** *"Bikin skripsi pakai AI, tapi masih teks biru dan sitasi ngarang?"*
- **Voiceover (EN, ~11 words):** *"Writing research with AI, still stuck with blue headings and fake DOIs?"*
- **SFX:** `00:00.0` Soft airy swell → `00:01.4, 00:01.7, 00:02.0` crisp error clicks → `00:03.2` glass light-sweep shimmer → `00:04.1` velocity whip-whoosh.

---

### SHOT 02 · `00:04.5 – 00:09.5` (Frame `270 – 570`) — **HERO REVEAL: APA ITU `writie v4.0`**
- **Kamera & Lensa:** `50mm` (`f/2.8`). Kamera *pull-back* dinamis saat `ancient-book.glb` meluncur mulus dan **mendarat presisi di atas meja kerja** di dalam diorama `retro-library.glb` yang baru terungkap.
- **Animasi 3D & UI:**
  - `00:04.5`: *Dynamic pill* di bagian atas melebar otomatis (`[logo] writie · v4.0`).
  - `00:05.0`: Kartu kaca *frosted glass* di bagian bawah naik dengan *overshoot* halus (`cubic-bezier(0.16, 1, 0.3, 1)`):
    - Judul: **"Apa itu writie?"**
    - Subteks: *"13 skill AI agent yang bekerja seperti profesor pembimbing — dari skripsi, jurnal Q1, hibah, hingga paten."*
    - Chip monokrom: `Antigravity` · `Claude` · `Cursor` · `Codex`
- **Voiceover (ID, ~13 kata):** *"Kenalan sama writie v4.0 — 13 skill AI riset sekelas profesor pembimbing."*
- **Voiceover (EN, ~12 words):** *"Meet writie v4.0 — thirteen professor-grade AI skills for serious research."*
- **SFX:** `00:04.5` Soft sub-bass impact saat buku menyentuh meja + warm minimalist pad (A-major add9) mulai masuk → `00:05.1` tactile glass pop.

---

### SHOT 03 · `00:09.5 – 00:15.5` (Frame `570 – 930`) — **CARA KERJA 01 & 02 (Real Data + DOI & Mendeley MCP)**
- **Kamera & Lensa:** `35mm` Orbit Dolly. Kamera mengorbit halus dari meja kerja menyusuri rak-rak buku 3D `retro-library.glb` (parallax 3 lapis: rak buku belakang `0.35x`, kartu kaca tengah `1.0x`, chip depan `1.2x`).
- **Sub-Shot 03A (`00:09.5 – 00:12.5`) — Langkah 01 / 04: *Minta Data Riil Dulu***
  - Kartu kaca meluncur masuk (*whip-pan* + *directional motion blur*).
  - Di dalam kartu: badge `REAL-DATA GATE` berdenyut lembut + 3 chip file (`data.csv`, `kuesioner.xlsx`, `SPSS`) masuk berurutan — *"AI berhenti & minta data aslimu dulu. Nol data fiktif."*
- **Sub-Shot 03B (`00:12.5 – 00:15.5`) — Langkah 02 / 04: *100% DOI Nyata + Mendeley MCP***
  - *Whip-cut* ke kartu langkah 02 saat kamera menyorot rak buku 3D.
  - Di dalam kartu: animasi verifikasi `DOI: 10.1038/s41586-021-03819-2` → stempel `VERIFIED · CLEAN` + `Mendeley JSON MCP (0 API Key)`.
- **Voiceover (ID, ~17 kata):** *"Pertama, writie minta data riilmu dulu. Lalu verifikasi 100% DOI nyata langsung dari OpenAlex dan Mendeley."*
- **Voiceover (EN, ~17 words):** *"First, writie asks for your real data. Then verifies every DOI live via OpenAlex and Mendeley."*
- **SFX:** `00:09.5` & `00:12.5` velocity whip-whoosh + soft sub-tick → `00:13.8` crisp verification chime saat stempel `VERIFIED` muncul.

---

### SHOT 04 · `00:15.5 – 00:21.5` (Frame `930 – 1290`) — **CARA KERJA 03 & 04 (Pre-Turnitin + Ekspor Siap Kumpul)**
- **Kamera & Lensa:** `50mm` Low-Angle Hero Orbit mengelilingi meja komputer retro & buku terbuka di diorama 3D.
- **Sub-Shot 04A (`00:15.5 – 00:18.5`) — Langkah 03 / 04: *Pre-Turnitin Gratis & Auto-Rewrite***
  - Di dalam kartu kaca: bar estimasi kemiripan **turun mulus secara real-time dari `42.0%` → `3.8%`** (merah → hijau), diikuti stempel **`Auto-Rewrite Loop · PASS (<5%)`** (`42 Pola Boilerplate` · `OpenAlex 6-gram` · `statcheck`).
- **Sub-Shot 04B (`00:18.5 – 00:21.5`) — Langkah 04 / 04: *Ekspor Siap Kumpul***
  - Di dalam kartu kaca: 3 baris spesifikasi terkunci berurutan dengan *tick*:
    - `Warna Teks` → **`#000000 Hitam Murni`**
    - `Font 4-Slot` → **`Times New Roman 12pt`**
    - `Gaya Tabel` → **`Tabel Terbuka (booktabs)`**
  - Chip output: `Word .docx` · `LaTeX` · `Quarto` · `Typst`.
- **Voiceover (ID, ~16 kata):** *"Cek plagiasi gratis lewat Pre-Turnitin otomatis, lalu ekspor hitam pekat Times New Roman siap kumpul."*
- **Voiceover (EN, ~16 words):** *"Runs a free Pre-Turnitin auto-rewrite check, then exports pure-black Times New Roman ready to submit."*
- **SFX:** `00:16.0–00:17.2` mechanical rapid ticks saat angka `42.0% → 3.8%` turun → `00:17.3` bright glass chime → `00:19.2, 00:19.5, 00:19.8` 3 crisp lock ticks.

---

### SHOT 05 · `00:21.5 – 00:25.5` (Frame `1290 – 1530`) — **PROOF IN NUMBERS (Staggered Glass Parallax)**
- **Kamera & Lensa:** `35mm` Elevated Crane Shot naik perlahan memperlihatkan keseluruhan diorama perpustakaan 3D dengan *depth-of-field* lembut di belakang.
- **Animasi 3D & UI:**
  - 3 kartu *frosted glass* meluncur masuk berjenjang (`stagger 120ms`) dengan *rolling number counter*:
    1. **`13`** — *Skill spesialis riset*
    2. **`08`** — *Auditor CLI + Mendeley MCP*
    3. **`00`** — *API key berbayar (100% gratis)*
- **Voiceover (ID, ~10 kata):** *"Tiga belas skill, delapan auditor CLI, nol API key berbayar."*
- **Voiceover (EN, ~10 words):** *"Thirteen skills, eight CLI auditors, zero paid API keys."*
- **SFX:** `00:21.5` Rising whoosh + bass thump → rapid soft ticker clicks sinkron dengan *counter* angka.

---

### SHOT 06 · `00:25.5 – 00:30.0` (Frame `1530 – 1800`) — **APPLE KEYNOTE FINALE CTA**
- **Kamera & Lensa:** `50mm` Wide Hero Pull-Out. Diorama 3D perlahan menyatu (*dissolve* lembut) ke kanvas terang `#F5F5F7` yang ultra-bersih.
- **Animasi 3D & UI:**
  - `00:25.6`: Logo `writie` muncul di tengah (`scale 0.85 → 1.0`, overshoot spring) diikuti *masked reveal* **`writie`** & *"Riset jujur. Tulisan rapi."*
  - `00:26.3`: Kapsul gelap `#1D1D1F` muncul: **`npx skills add qiuuuz/writie --all`**.
  - `00:27.3`: Kursor monokrom meluncur masuk, **mengklik kapsul** (`scale 0.96 → 1.0`) dengan *expanding click ripple*.
  - `00:27.6 – 00:30.0`: URL **`writie-tools.vercel.app`** + footer `Open-source · github.com/qiuuuz/writie` bertahan bersih hingga akhir.
- **Voiceover (ID, ~8 kata):** *"writie. Riset jujur, tulisan rapi. Coba gratis sekarang."*
- **Voiceover (EN, ~8 words):** *"writie. Honest research, clean writing. Try it free."*
- **SFX:** `00:25.5` Breath riser → `00:25.7` warm sub-thump + crystal glass chime (A-major add9) → `00:27.3` crisp mouse click → decay halus ke `00:30.0`.

---

## 3. Panduan Compositing After Effects & Graph Editor

| Parameter | Nilai Rekomendasi |
| :--- | :--- |
| **Comp Settings** | `1080 × 1920`, `60 fps`, `00:00:30:00`, Color Working Space `sRGB IEC61966-2.1` |
| **Whip-Pan Curve** | Speed Graph: Incoming `85%`, Outgoing `85%` (`cubic-bezier(0.85, 0, 0.15, 1)`) |
| **Apple Card Settle** | Value Graph: `cubic-bezier(0.16, 1, 0.3, 1)` — snap cepat di 20% awal, berhenti halus di 80% sisa |
| **Motion Blur** | `Shutter Angle: 180°`, `Shutter Phase: -90°`, aktifkan di semua layer yang *whip-pan* |
| **Frosted Glass AE** | Adjustment Layer + `Gaussian Blur (30)` + `Solid #FFFFFF (Opacity 72%)` + `Stroke 1.5px #FFFFFF` + `Drop Shadow (Opacity 8%, Distance 18, Softness 64)` |
| **3D Render Passes** | Export dari Blender/C4D sebagai **PNG/EXR sequence** dengan pass `Beauty`, `Shadow Catcher`, dan `Mist/Z-Depth` (untuk kontrol blur latar di AE) |

---

## 4. Checklist Audio Mix & Export Final MP4

- **Audio Loudness:** Master di **`-14 LUFS`** (`True Peak ≤ -1.0 dBTP`) agar suara jernih dan tidak terkompresi kasar oleh TikTok/Reels/Shorts.
- **Balance:** Voiceover `-12 dB` (jelas di depan), SFX `-16 s/d -14 dB` (tajam di *cut*), Ambient Pad `-26 dB` (hangat, tidak menabrak VO).
- **Export Settings (Media Encoder / FFmpeg):**
  ```bash
  ffmpeg -i master_prores.mov \
    -c:v libx264 -profile:v high -level 4.2 -crf 17 -pix_fmt yuv420p \
    -r 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
    writie-v4-3d-commercial-30s.mp4
  ```
