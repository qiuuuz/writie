import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

gsap.registerPlugin(ScrollTrigger);
/* Prevent iOS Safari / Android Chrome URL-bar hide/show from jumping scroll animations */
ScrollTrigger.config({ ignoreMobileResize: true });

/* ==========================================================================
   1. CLI VERIFIER SAMPLES & UI CONTROLS (White-Black Default, Lang, Copy)
   ========================================================================== */
const CLI_SAMPLES = {
  sloplint: `$ python skills/skripsi-tesis-disertasi/scripts/academic_sloplint.py draft.docx --fix-docx --open-tables --strict-originality --web-check

# writie Academic Sloplint: draft_clean.docx -> PASS
- Safe Sanitized Copy : draft_clean.docx (original preserved, #000000 black + 4-slot Times New Roman)
- Pre-Turnitin Risk   : VERY LOW (<5% — publication-ready)
- Boilerplate Hits    : 0 / 42 ID+EN patterns | Direct Quotes: 2.1% (<= 5%)
- OpenAlex + Wiki     : 0 / 8 sampled sentences overlapped (0.0% web overlap)`,

  mendeley: `$ node mcp/mendeley-json-mcp.mjs   # Mendeley & Zotero CSL-JSON / Better BibTeX (Zero API Key)

[MCP] Server ready: writie-mendeley-json v1.1.0 (5 tools)
-> mendeley_search({ query: "AlphaFold", library_path: "references/zotero-library.json" })
   Matched 1 verified item: Jumper et al. (2021), Nature, DOI: 10.1038/s41586-021-03819-2
-> mendeley_recency_audit({ years: 10 })
   primary_journal_pct: 100% | within_last_10_years_pct: 100% (SINTA/OJS READY)`,

  scholar: `$ python skills/literature-intelligence/scripts/scholar_cli.py journal-check "2041-1723"

# Journal Credibility & Anti-Predator Check: 2041-1723
- Verdict : VERIFIED IN DOAJ & OPENALEX
- Journal : Nature Communications | Publisher: Nature Portfolio (GB) | APC: 6150 EUR
- Metrics : Works: 95,245 | h-index: 794 | 2yr-IF-proxy: 20.91

$ python skills/literature-intelligence/scripts/scholar_cli.py verify-doi 10.1038/s41586-021-03819-2

- [VERIFIED] 10.1038/s41586-021-03819-2
  Title   : Highly accurate protein structure prediction with AlphaFold (2021)
  Venue   : Nature | Cited by: 28,410 | Retraction Watch: CLEAN (0 notices)

$ python skills/literature-intelligence/scripts/scholar_cli.py search "kepatuhan pajak UMKM" --indonesia --limit 3
1. Digitalisasi Akuntansi dan Kepatuhan Pajak UMKM di Indonesia (2024)
   - Venue: Jurnal Akuntansi Multiparadigma | DOI: Verified | OpenAlex ID-Affiliation`,

  statcheck: `$ python skills/profesor-research-mentor/scripts/stat_and_consistency_check.py manuscript/bab4.docx

# Statistical Consistency Audit: bab4.docx
- Statistical Tests Parsed (t, F, r, chi2, Z): 6
- Flagged Discrepancies: 1
- 'p = .000' Formatting Errors: 1

## Parsed Test Results
- [OK]   t(48) = 2.42, p = .019 -> recomputed two-tailed p = 0.01934
- [OK]   F(2, 87) = 5.14, p = .008 -> recomputed two-tailed p = 0.00776
- [FLAG] t(32) = 1.31, p = .038 -> DECISION MISMATCH at alpha=0.05: recomputed p = 0.1995`,

  docx: `$ python skills/skripsi-tesis-disertasi/scripts/audit_docx.py submission/skripsi-final.docx

# DOCX Structural Audit: skripsi-final.docx
- Valid OOXML Package: True | Approx. Words: 18,420 | Tables: 14
- Detected Word Fields: PAGE, SEQ, TOC (updateFieldsOnOpen=True)

## Sections
- Section 1 (initial) : 210.0x297.0 mm portrait | Margins T/B/L/R: 4.0/3.0/4.0/3.0 cm | PageNum: lowerRoman (start=1)
- Section 2 (nextPage): 210.0x297.0 mm portrait | Margins T/B/L/R: 4.0/3.0/4.0/3.0 cm | PageNum: decimal (start=1, diffFirstPage=True)
- Warnings: None detected in OOXML structure.`,

  doctor: `$ python skills/karya-ilmiah-router/scripts/env_doctor.py

# Scholarly Environment Doctor Report
- pandoc   : INSTALLED (pandoc 3.4)
- quarto   : INSTALLED (1.6.39)
- xelatex  : INSTALLED (TeX Live)
- soffice  : INSTALLED (LibreOffice 24.8 — visual PDF page verify ready)
- openalex : REACHABLE (HTTP 200) | crossref : REACHABLE (HTTP 200)

Recommended Strategy:
- Single-Source Markdown (Quarto + BibTeX + CSL) & Word OOXML pipelines READY.`
};

const isCoarsePointer = window.matchMedia("(pointer: coarse)").matches;

const state = {
  lang: "id",
  theme: "paper",
  orbiting: false,
  reducedMotion: window.matchMedia("(prefers-reduced-motion: reduce)").matches,
  skillYawOffset: 0,
  bookFloatAmp: 1.0,
  pointerX: 0,
  pointerY: 0
};

const toastEl = document.getElementById("copy-toast");
let toastTimer = null;

function showToast(msg) {
  if (!toastEl) return;
  toastEl.textContent = msg;
  toastEl.classList.add("is-visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove("is-visible"), 1900);
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    showToast(state.lang === "id" ? "Perintah tersalin!" : "Command copied!");
  } catch {
    showToast(text);
  }
}

document.querySelectorAll("[data-copy-target]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const target = document.getElementById(btn.getAttribute("data-copy-target"));
    if (target) copyText(target.textContent.trim());
  });
});

document.querySelectorAll("[data-copy-skill]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const skill = btn.getAttribute("data-copy-skill");
    copyText(`npx skills add qiuuuz/writie --skill ${skill} --agent '*' --global --copy -y`);
  });
});

document.querySelectorAll("[data-cli-tab]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const key = btn.getAttribute("data-cli-tab");
    document.querySelectorAll("[data-cli-tab]").forEach((b) => {
      b.setAttribute("aria-selected", String(b === btn));
    });
    const out = document.getElementById("cli-output");
    if (out && CLI_SAMPLES[key]) out.textContent = CLI_SAMPLES[key];
  });
});

const langBtn = document.getElementById("lang-toggle");
const themeBtn = document.getElementById("theme-toggle");
const themeLabel = document.getElementById("theme-label");

function updateThemeButtonLabel() {
  if (!themeLabel) return;
  if (state.theme === "paper") {
    themeLabel.textContent = state.lang === "id" ? "Mode Hitam" : "Ink Mode";
  } else {
    themeLabel.textContent = state.lang === "id" ? "Mode Putih" : "White Mode";
  }
}

if (langBtn) {
  langBtn.addEventListener("click", () => {
    state.lang = state.lang === "id" ? "en" : "id";
    document.documentElement.lang = state.lang;
    const attr = state.lang === "id" ? "data-i18n-id" : "data-i18n-en";
    document.querySelectorAll(`[${attr}]`).forEach((el) => {
      el.textContent = el.getAttribute(attr);
    });
    updateThemeButtonLabel();
  });
}

/* ==========================================================================
   2. ALL-DEVICE THREE.JS STAGE & ADAPTIVE ASPECT-RATIO CAMERA
   ========================================================================== */
const canvas = document.getElementById("webgl-stage");
const hudStatus = document.getElementById("hud-status");
const hudAct = document.getElementById("hud-act");
const spineFill = document.getElementById("spine-fill");

function getDeviceTier() {
  const w = window.innerWidth;
  const h = window.innerHeight;
  if (w <= 640 && h > w) return "mobile-portrait";
  if (w <= 1024 && h > w) return "tablet-portrait";
  if (w <= 960 && w >= h) return "mobile-landscape";
  return "desktop";
}

/* Automatically widens vertical FOV on narrow portrait phones/tablets so 3D models never clip horizontally */
function computeAdaptiveFov() {
  const aspect = window.innerWidth / Math.max(window.innerHeight, 1);
  if (aspect >= 1.0) return 36;
  return Math.min(54, Math.round(36 / Math.pow(aspect, 0.44)));
}

const isMobileGpu = window.innerWidth <= 768 || isCoarsePointer;

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: !isMobileGpu || window.devicePixelRatio < 2,
  alpha: true,
  powerPreference: "high-performance"
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, isMobileGpu ? 1.65 : 2.0));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.04;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.92;

const camera = new THREE.PerspectiveCamera(
  computeAdaptiveFov(),
  window.innerWidth / window.innerHeight,
  0.1,
  100
);

const camRig = {
  posX: 0.0,
  posY: 0.6,
  posZ: 6.4,
  lookX: 0.0,
  lookY: 0.0,
  lookZ: 0.0
};

/* Crisp white daylight studio lighting */
const ambientLight = new THREE.AmbientLight(0xffffff, 0.75);
scene.add(ambientLight);

const keyLight = new THREE.DirectionalLight(0xffffff, 1.85);
keyLight.position.set(-4.5, 9.0, 7.0);
keyLight.castShadow = true;
const shadowRes = isMobileGpu ? 512 : 1024;
keyLight.shadow.mapSize.set(shadowRes, shadowRes);
keyLight.shadow.bias = -0.0004;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0xf6f8ff, 0.8);
fillLight.position.set(6.0, 4.0, 5.5);
scene.add(fillLight);

const shadowPlane = new THREE.Mesh(
  new THREE.PlaneGeometry(26, 26),
  new THREE.ShadowMaterial({ opacity: 0.1 })
);
shadowPlane.rotation.x = -Math.PI / 2;
shadowPlane.position.y = -2.05;
shadowPlane.receiveShadow = true;
scene.add(shadowPlane);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.enabled = false;
controls.minDistance = 1.8;
controls.maxDistance = 14.0;
controls.enablePan = true;

/* Unified physical assembly: Book + Mini Library */
const dioramaAssembly = new THREE.Group();
scene.add(dioramaAssembly);

const libraryRig = new THREE.Group();
dioramaAssembly.add(libraryRig);

const bookRig = new THREE.Group();
/* YXZ Euler order gives exact yaw -> upward pitch -> diagonal roll matching the user's reference photo! */
bookRig.rotation.order = "YXZ";
const bookFloat = new THREE.Group();
bookRig.add(bookFloat);
dioramaAssembly.add(bookRig);

const deskLanding = {
  x: -0.88,
  y: -0.925,
  z: 0.02,
  scale: 0.19
};

/* Soft Ambient-Occlusion Contact Shadow right on the wooden tabletop beneath the landed book! */
function createBookContactShadow() {
  const sz = 128;
  const c = document.createElement("canvas");
  c.width = sz;
  c.height = sz;
  const ctx = c.getContext("2d");
  const grad = ctx.createRadialGradient(sz / 2, sz / 2, sz * 0.08, sz / 2, sz / 2, sz * 0.48);
  grad.addColorStop(0.0, "rgba(28, 18, 6, 0.62)");
  grad.addColorStop(0.55, "rgba(28, 18, 6, 0.26)");
  grad.addColorStop(1.0, "rgba(28, 18, 6, 0.0)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, sz, sz);

  const tex = new THREE.CanvasTexture(c);
  const mat = new THREE.MeshBasicMaterial({
    map: tex,
    transparent: true,
    opacity: 0.0,
    depthWrite: false
  });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(0.68, 0.48), mat);
  mesh.rotation.x = -Math.PI / 2;
  return mesh;
}

const deskContactShadow = createBookContactShadow();
dioramaAssembly.add(deskContactShadow);

function normalizeModel(gltfScene, targetSpan, isBook = false) {
  gltfScene.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(gltfScene);
  const size = new THREE.Vector3();
  const center = new THREE.Vector3();
  box.getSize(size);
  box.getCenter(center);

  const maxDim = Math.max(size.x, size.y, size.z, 0.001);
  const scale = targetSpan / maxDim;

  const wrapper = new THREE.Group();
  gltfScene.scale.setScalar(scale);
  gltfScene.position.set(-center.x * scale, -center.y * scale, -center.z * scale);

  gltfScene.traverse((child) => {
    if (!child.isMesh) return;
    child.castShadow = true;
    child.receiveShadow = true;
    const mats = Array.isArray(child.material) ? child.material : [child.material];
    mats.forEach((mat) => {
      if (!mat) return;
      if (isBook) {
        if (mat.emissiveMap) mat.emissiveIntensity = 0.62;
        if (mat.transparent) {
          mat.depthWrite = true;
          mat.alphaTest = 0.04;
        }
      } else {
        mat.envMapIntensity = 1.05;
      }
      mat.needsUpdate = true;
    });
  });

  wrapper.add(gltfScene);
  wrapper.updateMatrixWorld(true);

  const normBox = new THREE.Box3().setFromObject(wrapper);
  const normSize = new THREE.Vector3();
  normBox.getSize(normSize);

  return { wrapper, normSize };
}

/* ==========================================================================
   HERO START ANGLE (Calibrated to Match User's Reference Screenshot!)
   - Left leather clasp visible on the left, slightly elevated
   - Bookmark crest spike at top of spine tilted ~15° clockwise to the right
   - Open rune/diagram spread facing toward the reader
   - Right fluttering page & stacked right-hand page layers visible in 3/4 perspective
   - Mini Library softly staged behind/below, gliding forward as the book lands on the desk!
   ========================================================================== */
function applyHeroStartState() {
  const tier = getDeviceTier();
  const portrait = tier === "mobile-portrait" || tier === "tablet-portrait";

  dioramaAssembly.position.set(0, 0, 0);
  dioramaAssembly.rotation.set(0, -0.16, 0);
  state.bookFloatAmp = 1.0;
  deskContactShadow.material.opacity = 0.0;

  if (portrait) {
    /* On portrait phones/tablets: place the Open Book cleanly in the TOP open window above the Hero card! */
    camRig.posX = 0.0;
    camRig.posY = 0.55;
    camRig.posZ = tier === "mobile-portrait" ? 7.5 : 7.0;
    camRig.lookX = 0.0;
    camRig.lookY = -0.62;
    camRig.lookZ = 0.0;

    libraryRig.position.set(0.0, -0.95, -5.2);
    libraryRig.scale.setScalar(0.62);

    /* Centered camera view -> clean unobstructed book in upper viewport window */
    bookRig.position.set(0.02, 0.76, 2.75);
    bookRig.rotation.set(-0.38, -0.26, -0.24);
    bookRig.scale.setScalar(tier === "mobile-portrait" ? 0.64 : 0.74);
  } else {
    /* Desktop & Landscape:
       - Left Hero card occupies Cols 1-5; Right Cols 6-12 are 100% open stage!
       - Book is sized & lifted cleanly so its right pages never clip the viewport edge
         and its bottom rim stays well above the bottom-right HUD pill! */
    camRig.posX = -0.75;
    camRig.posY = 0.85;
    camRig.posZ = 6.65;
    camRig.lookX = -0.25;
    camRig.lookY = 0.08;
    camRig.lookZ = 0.0;

    /* Tuck Mini Library neatly behind on the right in deep space so it doesn't poke out under the Left Hero card */
    libraryRig.position.set(1.55, -0.35, -5.4);
    libraryRig.scale.setScalar(0.58);

    bookRig.position.set(1.16, 0.52, 2.85);
    bookRig.rotation.set(-0.4, -0.78, -0.24);
    bookRig.scale.setScalar(tier === "mobile-landscape" ? 0.64 : 0.74);
  }
}

const manager = new THREE.LoadingManager();
manager.onProgress = (_url, loaded, total) => {
  const pct = Math.min(100, Math.round((loaded / Math.max(total, 1)) * 100));
  if (hudStatus) {
    hudStatus.textContent =
      state.lang === "id" ? `Memuat 3D · ${pct}%` : `Loading 3D · ${pct}%`;
  }
};
manager.onLoad = () => {
  if (hudStatus) {
    hudStatus.textContent =
      state.lang === "id"
        ? "Scroll: Buku ke Meja -> Tur Lab"
        : "Scroll: Book to Desk -> Lab Tour";
  }
};

const loader = new GLTFLoader(manager);

Promise.all([
  loader.loadAsync("./assets/models/ancient-book.glb"),
  loader.loadAsync("./assets/models/retro-library.glb")
])
  .then(([bookGltf, libraryGltf]) => {
    const bookRes = normalizeModel(bookGltf.scene, 2.6, true);
    bookFloat.add(bookRes.wrapper);

    const libRes = normalizeModel(libraryGltf.scene, 5.0, false);
    libraryRig.add(libRes.wrapper);

    /* Find the actual wooden table mesh(es) by material name 'm_table' and raycast straight
       down onto the open middle area of the left yellow study table (x = -0.88, z = +0.02)! */
    dioramaAssembly.position.set(0, 0, 0);
    dioramaAssembly.rotation.set(0, 0, 0);
    libraryRig.position.set(0, 0, 0);
    libraryRig.scale.setScalar(1.0);
    dioramaAssembly.updateMatrixWorld(true);

    const tableMeshes = [];
    libraryGltf.scene.traverse((child) => {
      if (!child.isMesh) return;
      const mats = Array.isArray(child.material) ? child.material : [child.material];
      if (mats.some((m) => m && m.name === "m_table")) {
        tableMeshes.push(child);
      }
    });

    const targetDeskBookScale = 0.19;
    const probeOrigin = new THREE.Vector3(-0.88, 4.0, 0.02);
    const raycaster = new THREE.Raycaster(probeOrigin, new THREE.Vector3(0, -1, 0));
    const hits = tableMeshes.length ? raycaster.intersectObjects(tableMeshes, true) : [];

    const surfacePt = hits.length
      ? dioramaAssembly.worldToLocal(hits[0].point.clone())
      : new THREE.Vector3(-0.88, -0.971, 0.02);

    /* Place soft AO contact shadow decal directly on the wooden tabletop surface */
    deskContactShadow.position.set(surfacePt.x, surfacePt.y + 0.003, surfacePt.z);
    deskContactShadow.scale.setScalar(0.9);
    deskContactShadow.rotation.z = 0.22;

    /* Flat outer covers sit at -0.045 in raw book coords (~-0.048 at scale 0.19),
       so +0.045 rests both covers flush on the yellow tabletop with zero air gap! */
    deskLanding.scale = targetDeskBookScale;
    deskLanding.x = surfacePt.x;
    deskLanding.y = surfacePt.y + 0.045;
    deskLanding.z = surfacePt.z;

    buildScrollJourney();
  })
  .catch((err) => {
    console.error("3D GLB load error:", err);
    if (hudStatus) hudStatus.textContent = "3D Offline";
  });

/* ==========================================================================
   3. ALL-DEVICE 5-ACT SCROLL CHOREOGRAPHY
   ========================================================================== */
let masterTimeline = null;

function buildScrollJourney() {
  if (masterTimeline) {
    masterTimeline.scrollTrigger?.kill();
    masterTimeline.kill();
  }
  applyHeroStartState();

  if (state.reducedMotion) {
    state.bookFloatAmp = 0;
    libraryRig.position.set(0, 0, 0);
    libraryRig.scale.setScalar(1.0);
    bookRig.position.set(deskLanding.x, deskLanding.y, deskLanding.z);
    bookRig.rotation.set(-Math.PI / 2, 0.22, 0);
    bookRig.scale.setScalar(deskLanding.scale);
    return;
  }

  const tier = getDeviceTier();
  const portrait = tier === "mobile-portrait" || tier === "tablet-portrait";
  /* On portrait screens, shifting lookY downward (-0.95..-1.25) raises the 3D scene into the clear top window! */
  const portraitLookYOffset = tier === "mobile-portrait" ? -1.05 : portrait ? -0.85 : 0.0;

  masterTimeline = gsap.timeline({
    defaults: { ease: "power2.inOut" },
    scrollTrigger: {
      trigger: "#main-content",
      start: "top top",
      end: "bottom bottom",
      scrub: 0.85,
      onUpdate: (self) => {
        if (spineFill) {
          spineFill.style.transform = `scaleY(${self.progress.toFixed(4)})`;
        }
      }
    }
  });

  /* ACT 1 -> ACT 2 (0.0 -> 1.1):
     - Mini Library glides forward to (0,0,0) full scale while the Open Book arcs down,
       flattens (`x = -Math.PI / 2`, `z = 0`), and lands flush on the wooden tabletop! */
  masterTimeline
    .to(
      libraryRig.position,
      { x: 0, y: 0, z: 0, duration: 1.05, ease: "power2.inOut" },
      0
    )
    .to(
      libraryRig.scale,
      { x: 1.0, y: 1.0, z: 1.0, duration: 1.05, ease: "power2.inOut" },
      0
    )
    .to(
      bookRig.position,
      {
        x: deskLanding.x,
        y: deskLanding.y,
        z: deskLanding.z,
        duration: 1.05,
        ease: "power2.inOut"
      },
      0
    )
    .to(
      bookRig.rotation,
      {
        x: -Math.PI / 2,
        y: 0.22,
        z: 0.0,
        duration: 1.05,
        ease: "power2.inOut"
      },
      0
    )
    .to(
      bookRig.scale,
      {
        x: deskLanding.scale,
        y: deskLanding.scale,
        z: deskLanding.scale,
        duration: 1.05,
        ease: "power2.inOut"
      },
      0
    )
    .to(state, { bookFloatAmp: 0.0, duration: 0.85 }, 0.1)
    .to(deskContactShadow.material, { opacity: 0.48, duration: 0.45, ease: "power2.in" }, 0.6)
    .to(
      dioramaAssembly.rotation,
      { y: -0.08, duration: 1.05 },
      0
    )
    .to(
      camRig,
      {
        posX: portrait ? -2.35 : -2.85,
        posY: portrait ? 2.05 : 1.95,
        posZ: portrait ? 6.65 : 5.65,
        lookX: portrait ? 0.05 : 1.65,
        lookY: -0.35 + portraitLookYOffset,
        lookZ: -0.1,
        duration: 1.05
      },
      0
    )

    /* ACT 2 -> ACT 3 (1.1 -> 2.1): TOUR BOOKSHELVES & WINDOW BLINDS (Cleanly inside Right Cols 7-12!) */
    .to(
      dioramaAssembly.rotation,
      { y: 0.26, duration: 1.0 },
      1.1
    )
    .to(
      camRig,
      {
        posX: portrait ? -1.55 : -2.35,
        posY: portrait ? 1.18 : 1.05,
        posZ: portrait ? 5.15 : 4.85,
        lookX: portrait ? -0.05 : -1.85,
        lookY: -0.12 + portraitLookYOffset * 0.78,
        lookZ: -0.75,
        duration: 1.0
      },
      1.1
    )

    /* ACT 3 -> ACT 4 (2.1 -> 3.1): CLOSE-UP OVER THE DESK (Cleanly inside Left Cols 1-6!) */
    .to(
      dioramaAssembly.rotation,
      { y: -0.2, duration: 1.0 },
      2.1
    )
    .to(
      camRig,
      {
        posX: portrait ? -1.55 : -1.95,
        posY: portrait ? 1.15 : 0.95,
        posZ: portrait ? 4.55 : 3.95,
        lookX: portrait ? 0.35 : 1.65,
        lookY: -0.55 + portraitLookYOffset * 0.7,
        lookZ: 0.08,
        duration: 1.0
      },
      2.1
    )

    /* ACT 4 -> ACT 5 (3.1 -> 4.1): FINALE — ELEVATED STUDIO PANORAMA FRAMED ABOVE INSTALL DOCK */
    .to(
      dioramaAssembly.rotation,
      { y: -0.06, duration: 1.0 },
      3.1
    )
    .to(
      camRig,
      {
        posX: -3.15,
        posY: 2.55,
        posZ: portrait ? 7.65 : 6.85,
        lookX: 0.0,
        lookY: portrait ? -0.3 + portraitLookYOffset * 0.85 : -0.95,
        lookZ: 0.0,
        duration: 1.0
      },
      3.1
    );

  /* Update HUD Act Label on Scroll */
  document.querySelectorAll("[data-act]").forEach((sec) => {
    ScrollTrigger.create({
      trigger: sec,
      start: "top 58%",
      end: "bottom 58%",
      onEnter: () => {
        if (hudAct) hudAct.textContent = sec.getAttribute("data-act");
      },
      onEnterBack: () => {
        if (hudAct) hudAct.textContent = sec.getAttribute("data-act");
      }
    });
  });
}

/* Interactive Skill Card Hover (Desktop pointers only) */
if (!isCoarsePointer) {
  document.querySelectorAll("[data-focus-yaw]").forEach((card) => {
    card.addEventListener("mouseenter", () => {
      const yaw = parseFloat(card.getAttribute("data-focus-yaw") || "0");
      state.skillYawOffset = (yaw - 1.2) * 0.1;
    });
    card.addEventListener("mouseleave", () => {
      state.skillYawOffset = 0;
    });
  });

  window.addEventListener("pointermove", (e) => {
    state.pointerX = (e.clientX / window.innerWidth - 0.5) * 2;
    state.pointerY = (e.clientY / window.innerHeight - 0.5) * 2;
  });
}

/* Theme Switcher (Default Paper White <-> Optional Obsidian Ink) */
if (themeBtn) {
  themeBtn.addEventListener("click", () => {
    state.theme = state.theme === "paper" ? "obsidian" : "paper";
    document.documentElement.setAttribute("data-theme", state.theme);
    renderer.toneMappingExposure = state.theme === "paper" ? 1.04 : 1.08;
    shadowPlane.material.opacity = state.theme === "paper" ? 0.1 : 0.28;
    updateThemeButtonLabel();
  });
}

/* Interactive Free 3D Orbit Toggle (+ Touch Exit Button in HUD) */
const orbitBtn = document.getElementById("orbit-toggle");
const hudExitBtn = document.getElementById("hud-exit-orbit");

function setOrbitMode(active) {
  state.orbiting = active;
  document.body.classList.toggle("is-orbiting", active);
  controls.enabled = active;
  if (orbitBtn) orbitBtn.setAttribute("aria-pressed", String(active));
  if (active) {
    gsap.to(libraryRig.position, { x: 0, y: 0, z: 0, duration: 0.45 });
    gsap.to(libraryRig.scale, { x: 1, y: 1, z: 1, duration: 0.45 });
    gsap.to(bookRig.position, { x: deskLanding.x, y: deskLanding.y, z: deskLanding.z, duration: 0.45 });
    gsap.to(bookRig.rotation, { x: -Math.PI / 2, y: 0.22, z: 0, duration: 0.45 });
    gsap.to(bookRig.scale, { x: deskLanding.scale, y: deskLanding.scale, z: deskLanding.scale, duration: 0.45 });
    gsap.to(deskContactShadow.material, { opacity: 0.48, duration: 0.45 });
    state.bookFloatAmp = 0;

    controls.target.set(0, -0.35, 0);
    camera.position.set(-2.9, 2.1, isMobileGpu ? 6.2 : 5.2);
    controls.update();
    if (hudStatus) {
      hudStatus.textContent =
        state.lang === "id" ? "Geser & Cubit Zoom" : "Drag & Pinch Zoom";
    }
  } else {
    ScrollTrigger.refresh();
    if (hudStatus) {
      hudStatus.textContent =
        state.lang === "id"
          ? "Scroll: Buku ke Meja -> Tur Lab"
          : "Scroll: Book to Desk -> Lab Tour";
    }
  }
}

if (orbitBtn) orbitBtn.addEventListener("click", () => setOrbitMode(!state.orbiting));
if (hudExitBtn) hudExitBtn.addEventListener("click", () => setOrbitMode(false));

window.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && state.orbiting) setOrbitMode(false);
});

let lastWidth = window.innerWidth;
let resizeTimer = null;
window.addEventListener("resize", () => {
  const newW = window.innerWidth;
  const newH = window.innerHeight;
  camera.fov = computeAdaptiveFov();
  camera.aspect = newW / Math.max(newH, 1);
  camera.updateProjectionMatrix();
  renderer.setSize(newW, newH);

  /* Only rebuild ScrollTrigger timeline if horizontal width actually changed (ignores mobile address bar height changes!) */
  if (Math.abs(newW - lastWidth) > 24) {
    lastWidth = newW;
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      buildScrollJourney();
      ScrollTrigger.refresh();
    }, 220);
  }
});

/* 60fps Render Loop */
const clock = new THREE.Clock();
const lookVec = new THREE.Vector3();
let smoothedYaw = 0;

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();

  if (!state.reducedMotion) {
    bookFloat.position.y = Math.sin(t * 1.5) * 0.055 * state.bookFloatAmp;
    bookFloat.rotation.z = Math.cos(t * 1.1) * 0.02 * state.bookFloatAmp;

    smoothedYaw = THREE.MathUtils.lerp(
      smoothedYaw,
      state.skillYawOffset + state.pointerX * 0.07,
      0.05
    );
    /* Apply gentle hover yaw to entire dioramaAssembly so Book stays glued to Desk! */
    if (state.bookFloatAmp < 0.05) {
      libraryRig.rotation.y = 0;
    }
  }

  if (state.orbiting) {
    controls.update();
  } else {
    const px = state.reducedMotion || isCoarsePointer ? 0 : state.pointerX * 0.14 + smoothedYaw * 0.5;
    const py = state.reducedMotion || isCoarsePointer ? 0 : -state.pointerY * 0.09;
    camera.position.set(camRig.posX + px, camRig.posY + py, camRig.posZ);
    lookVec.set(camRig.lookX, camRig.lookY, camRig.lookZ);
    camera.lookAt(lookVec);
  }

  renderer.render(scene, camera);
}

animate();
