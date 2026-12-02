# writie — 3D Promotional Static Web Showcase

Folder ini berisi website promosi statis 1-halaman untuk **writie** dengan desain *White-and-Black Swiss Glassmorphism*, font *self-hosted* **Helvetica**, dan koreografi **Three.js + GSAP ScrollTrigger** dua artefak 3D (`ancient-book.glb` -> mendarat ke meja kayu di dalam `retro-library.glb` -> tur keliling perpustakaan mini).

## 1. Menjalankan Secara Lokal

```bash
node web/server.mjs
```
Lalu buka `http://localhost:4173`.

## 2. Cara Deploy (100% Static Site — Tanpa Build Step!)

Karena folder `web/` adalah web statis murni (ES Modules `importmap`, aset `.glb`, `.svg`, `.ttf/.otf`, dan `.zip` sudah mandiri di dalam `web/`), Anda cukup mengarahkan **Root / Output Directory** ke `web`:

- **Vercel:**
  1. Import repositori GitHub ke Vercel.
  2. Set **Framework Preset** = `Other` dan **Root Directory** = `web`.
  3. Klik **Deploy** (atau jalankan `npx vercel web --prod`).
- **Netlify / Cloudflare Pages:**
  - Drag-and-drop folder `web/` langsung, atau set **Publish directory** = `web` (tanpa *Build command*).
- **GitHub Pages:**
  - Deploy folder `web/` menggunakan GitHub Actions `actions/upload-pages-artifact` (`path: ./web`).

## 3. Mengganti Placeholder URL Setelah Deploy

Setelah mendapatkan URL publik (misalnya `https://writie.vercel.app`), lakukan *Find & Replace* untuk string placeholder:

```text
https://YOUR-WRITIE-URL.vercel.app
```

String placeholder tersebut terdapat di **3 file**:
1. `README.md` (tombol badge `Explore 3D Web Showcase` & tautan teks di atas/bawah)
2. `plugin.json` (field `"homepage"`)
3. `web/index.html` (tag `<link rel="canonical">` & `<meta property="og:url">`)

Jika repositori sudah diunggah ke GitHub di bawah akun Anda, ganti juga placeholder `OWNER/karya-ilmiah-aiagent-skills` dengan `<username-github-anda>/<nama-repo>`.
