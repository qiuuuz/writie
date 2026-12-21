#!/usr/bin/env python3
"""writie v4.0 — Bright Apple-Glass 30s Portrait Commercial (After Effects Style).

1080x1920 (9:16 Portrait), 30 FPS, 30.00s, H.264 High Profile + AAC 192k layered SFX.
100% Bright (#F5F5F7) Swiss/Apple monochrome UI — zero AI-slop colors (only the real 3D
artwork and minimal functional status indicators carry color).

Usage:
    py promo/render_promo_v2.py --preview 2.2,7.0,14.2,17.4,28.4
    py promo/render_promo_v2.py
"""
from __future__ import annotations

import argparse
import array
import gc
import glob
import math
import os
import random
import shutil
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "promo"
ASSETS = ROOT / "writie-web" / "assets"
W, H, FPS, DUR = 1080, 1920, 30, 30.0
N_FRAMES = int(FPS * DUR)

# Strict Apple Bright Monochrome Palette (Zero AI-Slop)
PAPER = (245, 245, 247)      # #F5F5F7
WHITE = (255, 255, 255)
INK = (29, 29, 31)           # #1D1D1F
INK2 = (98, 98, 104)         # #626268
INK3 = (138, 138, 144)       # #8A8A90
BORDER_DARK = (29, 29, 31)
# Minimal functional micro-dots only
DOT_PASS = (22, 163, 74)
DOT_FAIL = (210, 48, 48)
SLOP_BLUE = (47, 84, 150)    # Word default blue (shown ONLY in "before" pain contrast)

FONT_DIR = ASSETS / "fonts"
MONO_PATH = Path(r"C:\Windows\Fonts\consola.ttf")


@lru_cache(maxsize=None)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    files = {
        "bold": FONT_DIR / "Helvetica-Bold.ttf",
        "reg": FONT_DIR / "Helvetica-Regular.ttf",
        "light": FONT_DIR / "Helvetica-Light.ttf",
    }
    path = (MONO_PATH if MONO_PATH.exists() else files["reg"]) if kind == "mono" else files[kind]
    return ImageFont.truetype(str(path), size)


# ---------------------------------------------------------------- AE Graph-Editor Easing
def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else hi if x > hi else x


def ease_out_expo(x: float) -> float:
    x = clamp(x)
    return 1.0 if x >= 1.0 else 1.0 - pow(2.0, -10.0 * x)


def ease_whip(x: float) -> float:
    """After Effects steep S-curve whip transition (fast spike at midpoint)."""
    x = clamp(x)
    return (pow(2.0, 16.0 * x - 8.0) / 2.0) if x < 0.5 else (2.0 - pow(2.0, -16.0 * x + 8.0)) / 2.0


def ease_out_back(x: float, s: float = 1.15) -> float:
    """Subtle Apple overshoot spring (4-5% settle)."""
    x = clamp(x) - 1.0
    return 1.0 + (s + 1.0) * (x ** 3) + s * (x ** 2)


def ease_io_cubic(x: float) -> float:
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def life(t: float, t_in: float, t_out: float, fade_in: float = 0.45, fade_out: float = 0.35) -> tuple[float, float]:
    ai = ease_out_expo((t - t_in) / fade_in)
    ao = ease_io_cubic((t - (t_out - fade_out)) / fade_out)
    return ai * (1.0 - ao), (1.0 - ai) * 44.0 - ao * 20.0


# ---------------------------------------------------------------- Assets
def load_assets():
    full = Image.open(ROOT / "docs" / "assets" / "writie-web-preview.jpg").convert("RGB")
    fw, fh = full.size
    # Clean 3D book & miniature library artwork crop (no old UI text)
    art = full.crop((int(fw * 0.50), int(fh * 0.12), int(fw * 0.955), int(fh * 0.95)))

    # Ultra-bright airy blurred backdrop for glass refraction
    bw, bh = int(W * 1.14), int(H * 1.14)
    s = max(bw / art.width, bh / art.height)
    big = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    left = (big.width - bw) // 2
    top = (big.height - bh) // 2
    bg = big.crop((left, top, left + bw, top + bh)).filter(ImageFilter.GaussianBlur(80))
    # Keep it unmistakably bright & airy
    bg = Image.blend(bg, Image.new("RGB", bg.size, PAPER), 0.52)

    raw = Image.open(ASSETS / "logo-writie.png")
    if raw.mode in ("RGBA", "LA") or "transparency" in raw.info:
        alpha = raw.convert("RGBA").getchannel("A")
    else:
        alpha = raw.convert("L").point(lambda v: 255 - v)
    logo = Image.new("RGBA", raw.size, INK + (0,))
    logo.putalpha(alpha)
    bbox = alpha.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    return art, bg, logo


ART, BG, LOGO = load_assets()


@lru_cache(maxsize=12)
def round_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    return m


@lru_cache(maxsize=12)
def shadow_mask(w: int, h: int, r: int, spread: int = 56, strength: int = 34) -> Image.Image:
    sh = Image.new("L", (w + spread * 2, h + spread * 2), 0)
    ImageDraw.Draw(sh).rounded_rectangle(
        (spread, spread + 16, spread + w, spread + h + 16), radius=r, fill=strength
    )
    return sh.filter(ImageFilter.GaussianBlur(spread / 2.2))


@lru_cache(maxsize=16)
def logo_sized(size: int) -> Image.Image:
    lw, lh = LOGO.size
    s = size / max(lw, lh)
    return LOGO.resize((max(1, int(lw * s)), max(1, int(lh * s))), Image.LANCZOS)


def scale_alpha(img_l: Image.Image, a: float) -> Image.Image:
    if a >= 0.999:
        return img_l
    return img_l.point(lambda v: int(v * clamp(a)))


# ---------------------------------------------------------------- Apple Glass & AE Primitives
def draw_apple_glass(base: Image.Image, layer_d: ImageDraw.ImageDraw, box, a: float, r: int = 44, tint: float = 0.78):
    """Apple visionOS/iOS frosted glass: soft ambient shadow + backdrop blur + inner specular rim."""
    if a <= 0.01:
        return
    x0, y0, x1, y1 = (int(v) for v in box)
    # Clamp crop safely inside canvas while preserving card geometry
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx1 <= cx0 + 2 or cy1 <= cy0 + 2:
        return
    w, h = x1 - x0, y1 - y0

    # Soft ambient drop shadow
    if x0 >= -60 and y0 >= -60 and x1 <= W + 60 and y1 <= H + 60:
        sh = shadow_mask(w, h, r)
        base.paste(Image.new("RGB", sh.size, (0, 0, 0)), (x0 - 56, y0 - 56), scale_alpha(sh, a))

    # Frosted backdrop blur
    cw, ch = cx1 - cx0, cy1 - cy0
    region = base.crop((cx0, cy0, cx1, cy1)).filter(ImageFilter.GaussianBlur(24))
    region = Image.blend(region, Image.new("RGB", (cw, ch), WHITE), tint)
    mask = round_mask(w, h, r).crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0))
    base.paste(region, (cx0, cy0), scale_alpha(mask, a))

    # Outer subtle hairline + inner bright specular highlight
    layer_d.rounded_rectangle((x0, y0, x1, y1), radius=r, outline=(255, 255, 255, int(235 * a)), width=2)
    layer_d.rounded_rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), radius=r + 1, outline=INK + (int(22 * a),), width=1)


def draw_masked_text(layer: Image.Image, x: int, y: int, s: str, f, color, prog: float, a: float = 1.0, anchor: str = "mm"):
    """After Effects Track-Matte masked line reveal: text rises from behind an invisible horizontal clip."""
    if a <= 0.01 or prog <= 0.005:
        return
    p = ease_out_expo(prog)
    # Measure bounds
    tmp_d = ImageDraw.Draw(layer)
    bbox = tmp_d.textbbox((x, y), s, font=f, anchor=anchor)
    pad = 10
    bx0, by0, bx1, by1 = max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(W, bbox[2] + pad), min(H, bbox[3] + pad)
    bw, bh = bx1 - bx0, by1 - by0
    if bw <= 0 or bh <= 0:
        return
    sub = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sub)
    rise = int((1.0 - p) * (bh + 12))
    sd.text((x - bx0, y - by0 + rise), s, font=f, fill=color + (int(255 * clamp(a)),), anchor=anchor)
    layer.alpha_composite(sub, (bx0, by0))


def text(d: ImageDraw.ImageDraw, xy, s: str, f, color, a: float, anchor: str = "mm"):
    if a > 0.01:
        d.text(xy, s, font=f, fill=color + (int(255 * clamp(a)),), anchor=anchor)


def paste_logo(layer: Image.Image, cx: int, cy: int, size: int, a: float):
    if a <= 0.01 or size < 4:
        return
    lg = logo_sized(size)
    if a < 0.999:
        lg = lg.copy()
        lg.putalpha(scale_alpha(lg.getchannel("A"), a))
    layer.alpha_composite(lg, (cx - lg.width // 2, cy - lg.height // 2))


def draw_chip_row(d: ImageDraw.ImageDraw, x: int, y: int, items: list[str], a: float, stagger_t: float = 1.0):
    f = font("mono", 27)
    cx = x
    for idx, it in enumerate(items):
        ca = a * ease_out_expo((stagger_t - idx * 0.14) / 0.35)
        if ca <= 0.01:
            continue
        dy = int((1.0 - ease_out_expo((stagger_t - idx * 0.14) / 0.35)) * 18)
        tw = d.textlength(it, font=f)
        pw = int(tw + 42)
        d.rounded_rectangle((cx, y + dy, cx + pw, y + 56 + dy), radius=28, fill=WHITE + (int(190 * ca),), outline=INK + (int(55 * ca),), width=2)
        text(d, (cx + 21, y + 29 + dy), it, f, INK, ca, anchor="lm")
        cx += pw + 14


def draw_cursor(d: ImageDraw.ImageDraw, x: int, y: int, scale: float, a: float):
    """Minimal monochrome Apple pointer arrow."""
    if a <= 0.01:
        return
    pts = [(0, 0), (0, 44), (11, 34), (19, 49), (25, 46), (17, 31), (31, 31)]
    poly = [(x + int(px * scale), y + int(py * scale)) for px, py in pts]
    d.polygon(poly, fill=INK + (int(255 * a),), outline=WHITE + (int(255 * a),))


# ---------------------------------------------------------------- Bright Background
def render_background(t: float) -> Image.Image:
    # Slow breathing zoom on bright airy 3D depth
    z = 1.14 - 0.10 * clamp(t / DUR)
    cw, ch = int(W * z), int(H * z)
    ox = (BG.width - cw) // 2 + int(math.sin(t * 0.22) * 22)
    oy = (BG.height - ch) // 2 + int(math.cos(t * 0.17) * 14)
    frame = BG.crop((ox, oy, ox + cw, oy + ch)).resize((W, H), Image.BILINEAR)

    # Extra clean bright paper on opening (0..4.0) and finale (25.5..30.0)
    paper_mix = max(
        0.72 * (1.0 - ease_io_cubic((t - 3.7) / 0.8)),
        0.88 * ease_io_cubic((t - 25.3) / 0.8),
    )
    if paper_mix > 0.005:
        frame = Image.blend(frame, Image.new("RGB", (W, H), PAPER), paper_mix)
    return frame


# ---------------------------------------------------------------- Scene 03 Step Definitions
STEPS = [
    ("01", "Minta data riil dulu", ["AI berhenti otomatis & meminta data", "aslimu sebelum menulis Bab IV."], ["data.csv", "kuesioner.xlsx", "SPSS"]),
    ("02", "Verifikasi DOI & Mendeley", ["Setiap sitasi diambil dari jurnal nyata", "& koleksi Mendeley CSL-JSON."], ["OpenAlex", "Crossref", "Mendeley MCP"]),
    ("03", "Pre-Turnitin & Auto-Rewrite", ["Cek 42 boilerplate & 6-gram OpenAlex,", "tulis ulang otomatis sampai aman."], ["42 Pola", "OpenAlex 6-gram", "statcheck"]),
    ("04", "Ekspor siap kumpul", ["100% hitam #000000, Times New Roman,", "dan Tabel Terbuka tanpa warna liar."], ["Word .docx", "LaTeX", "Quarto"]),
]
STEP_T0, STEP_LEN = 9.6, 3.0


def render_frame(t: float) -> Image.Image:
    base = render_background(t)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # Subtle micro camera vertical punch on major scene cuts (AE bass-impact feel)
    punch_y = 0
    for cut_t in (4.2, 9.6, 12.6, 15.6, 18.6, 21.6, 25.6):
        dt = t - cut_t
        if 0.0 <= dt < 0.22:
            punch_y += int(math.sin(dt / 0.22 * math.pi) * (1.0 - dt / 0.22) * 8)

    # ============================================================
    # SCENE 01 (0.0 - 4.2s): BRIGHT HOOK & PAIN CONTRAST
    # ============================================================
    if t < 4.35:
        out_p = ease_whip((t - 3.75) / 0.48)
        vis = 1.0 - out_p
        slide_out = int(-out_p * 120)

        # Top subtle badge
        a_top = ease_out_expo((t - 0.1) / 0.4) * vis
        hb = (335, 250 + slide_out, 745, 342 + slide_out)
        draw_apple_glass(base, d, hb, a_top, r=46)
        paste_logo(layer, 415, 296 + slide_out, 46, a_top)
        text(d, (460, 297 + slide_out), "writie  v4.0", font("bold", 38), INK, a_top, anchor="lm")

        # Masked kinetic headline
        draw_masked_text(layer, W // 2, 545 + slide_out, "Karya ilmiah dari AI?", font("bold", 84), INK, (t - 0.25) / 0.55, vis)
        draw_masked_text(layer, W // 2, 648 + slide_out, "Biasanya berantakan.", font("bold", 84), INK3, (t - 0.65) / 0.55, vis)

        # Frosted glass "Before -> After" morph card
        ca = ease_out_expo((t - 1.05) / 0.5) * vis
        cy_off = int((1.0 - ease_out_expo((t - 1.05) / 0.5)) * 60) + slide_out
        cb = (90, 810 + cy_off, 990, 1430 + cy_off)
        draw_apple_glass(base, d, cb, ca, r=44)

        # Wipe progress at t=2.45..3.25 transforms messy AI -> clean writie
        wipe = ease_io_cubic((t - 2.35) / 0.75)
        if wipe < 0.5:
            fa = ca * (1.0 - wipe * 2.0)
            text(d, (150, 900 + cy_off), "AI BIASA", font("mono", 28), INK3, fa, anchor="lm")
            rows = [
                ("Heading biru #2F5496 & font Calibri bocor", SLOP_BLUE),
                ("Sitasi & DOI dikarang dari memori model", DOT_FAIL),
                ("Definisi buku teks -> Turnitin merah 46%", DOT_FAIL),
            ]
            for idx, (label, col) in enumerate(rows):
                ra = fa * ease_out_expo((t - (1.25 + idx * 0.25)) / 0.35)
                ry = 1005 + idx * 120 + cy_off
                d.ellipse((150, ry - 10, 170, ry + 10), fill=col + (int(255 * ra),))
                text(d, (196, ry), label, font("reg", 36), INK, ra, anchor="lm")
        else:
            pa = ca * ((wipe - 0.5) * 2.0)
            text(d, (150, 900 + cy_off), "DENGAN WRITIE V4.0", font("mono", 28), INK, pa, anchor="lm")
            rows = [
                "100% Hitam #000000 & Times New Roman",
                "100% DOI Nyata + Mendeley JSON MCP",
                "Pre-Turnitin Gratis -> Risiko Sangat Rendah",
            ]
            for idx, label in enumerate(rows):
                ry = 1005 + idx * 120 + cy_off
                d.ellipse((150, ry - 10, 170, ry + 10), fill=DOT_PASS + (int(255 * pa),))
                text(d, (196, ry), label, font("bold", 36), INK, pa, anchor="lm")

        # Sleek light-sweep vertical line during morph
        if 0.02 < wipe < 0.98:
            lx = int(90 + wipe * 900)
            d.line((lx, 830 + cy_off, lx, 1410 + cy_off), fill=INK + (int(120 * vis),), width=4)

        text(d, (W // 2, 1550 + slide_out), "Referensi nyata. Data riil. Tanpa AI slop.", font("reg", 38), INK2, ease_out_expo((t - 1.55) / 0.5) * vis)

    # ============================================================
    # SCENE 02 (4.2 - 9.6s): APA ITU WRITIE (3D SHOWCASE + GLASS)
    # ============================================================
    if 4.05 < t < 9.75:
        a, dy = life(t, 4.2, 9.6, 0.5, 0.4)
        dy = int(dy) + punch_y

        # Morphing Dynamic-Island-style header pill
        pw = int(340 + 180 * ease_out_expo((t - 4.2) / 0.65))
        hb = (W // 2 - pw // 2, 235 + dy, W // 2 + pw // 2, 345 + dy)
        draw_apple_glass(base, d, hb, a, r=55)
        paste_logo(layer, W // 2 - 115, 290 + dy, 56, a)
        text(d, (W // 2 - 62, 291 + dy), "writie", font("bold", 54), INK, a, anchor="lm")
        text(d, (W // 2 + 95, 293 + dy), "v4.0", font("mono", 30), INK3, a, anchor="lm")

        # Real 3D Book + Library Artwork Card (slow Ken Burns parallax)
        a_art, dy_art = life(t, 4.45, 9.6, 0.55, 0.4)
        if a_art > 0.01:
            cw, chh = 940, 620
            prog = clamp((t - 4.45) / 5.1)
            zoom = 1.0 + 0.07 * prog
            sw = int(ART.width / zoom)
            shh = int(sw * chh / cw)
            sx = (ART.width - sw) // 2
            sy = int((ART.height - shh) * (0.64 - 0.14 * prog))
            card_img = ART.crop((sx, sy, sx + sw, sy + shh)).resize((cw, chh), Image.LANCZOS)
            x0, y0 = 70, int(430 + dy_art) + punch_y
            sh = shadow_mask(cw, chh, 42, 56, 46)
            base.paste(Image.new("RGB", sh.size, (0, 0, 0)), (x0 - 56, y0 - 56), scale_alpha(sh, a_art))
            base.paste(card_img, (x0, y0), scale_alpha(round_mask(cw, chh, 42), a_art))
            d.rounded_rectangle((x0, y0, x0 + cw, y0 + chh), radius=42, outline=WHITE + (int(220 * a_art),), width=2)

        # Glass Info Card
        a_card, dy_card = life(t, 4.85, 9.6, 0.55, 0.4)
        cy = int(1110 + dy_card) + punch_y
        cb = (70, cy, 1010, cy + 510)
        draw_apple_glass(base, d, cb, a_card, r=44)
        draw_masked_text(layer, 130, cy + 86, "Apa itu writie?", font("bold", 62), INK, (t - 5.0) / 0.5, a_card, anchor="lm")
        lines = [
            "13 skill AI agent yang bekerja",
            "seperti profesor pembimbing:",
            "skripsi, jurnal Q1, hibah, hingga paten.",
        ]
        for idx, ln in enumerate(lines):
            draw_masked_text(layer, 130, cy + 178 + idx * 56, ln, font("reg", 40), INK2, (t - (5.25 + idx * 0.14)) / 0.45, a_card, anchor="lm")
        draw_chip_row(d, 130, cy + 388, ["Antigravity", "Claude", "Cursor", "Codex"], a_card, t - 5.65)

    # ============================================================
    # SCENE 03 (9.6 - 21.6s): CARA KERJA WRITIE (4 AE WHIP CARDS)
    # ============================================================
    if 9.45 < t < 21.75:
        a_hdr, dy_hdr = life(t, 9.6, 21.6, 0.45, 0.35)
        hb = (255, int(250 + dy_hdr) + punch_y, 825, int(356 + dy_hdr) + punch_y)
        draw_apple_glass(base, d, hb, a_hdr, r=53)
        text(d, (W // 2, int(304 + dy_hdr) + punch_y), "Cara kerja writie", font("bold", 46), INK, a_hdr)

        for idx, (num, title, desc, chips) in enumerate(STEPS):
            t_in = STEP_T0 + idx * STEP_LEN
            t_out = t_in + STEP_LEN
            if not (t_in - 0.08 < t < t_out + 0.08):
                continue

            pin = ease_whip((t - t_in) / 0.42)
            pout = ease_whip((t - (t_out - 0.36)) / 0.36)
            sa = clamp(pin * 1.15) * (1.0 - pout)
            ox = int((1.0 - pin) * 320 - pout * 320)
            vel = abs((1.0 - pin) * pin) + abs((1.0 - pout) * pout)

            # Main frosted glass card (with subtle directional motion-blur ghost during whip)
            cb = (80 + ox, 470 + punch_y, 1000 + ox, 1450 + punch_y)
            if vel > 0.14:
                ghost_dx = int(28 * (1 if pout < 0.1 else -1))
                draw_apple_glass(base, d, (cb[0] + ghost_dx, cb[1], cb[2] + ghost_dx, cb[3]), sa * 0.25, r=46, tint=0.65)
            draw_apple_glass(base, d, cb, sa, r=46)

            # Parallax inner offset (slightly lags card for depth)
            px = int(ox * 1.12)
            text(d, (145 + px, 585 + punch_y), num, font("light", 124), INK3, sa, anchor="lm")
            text(d, (935 + px, 585 + punch_y), f"LANGKAH {num} / 04", font("mono", 26), INK3, sa, anchor="rm")
            text(d, (145 + px, 720 + punch_y), title, font("bold", 60), INK, sa, anchor="lm")
            for j, ln in enumerate(desc):
                text(d, (145 + px, 808 + j * 54 + punch_y), ln, font("reg", 38), INK2, sa, anchor="lm")

            # Live Micro-UI Visualization Box inside each step card!
            lt = t - t_in
            ub = (140 + ox, 955 + punch_y, 940 + ox, 1255 + punch_y)
            d.rounded_rectangle(ub, radius=28, fill=PAPER + (int(230 * sa),), outline=INK + (int(30 * sa),), width=2)

            if idx == 0:
                # Step 01: Interactive Real-Data-First Stop Gate
                pulse = 0.65 + 0.35 * math.sin(lt * 7.0)
                d.rounded_rectangle((176 + ox, 995 + punch_y, 480 + ox, 1051 + punch_y), radius=28, fill=INK + (int(240 * sa),))
                text(d, (328 + ox, 1024 + punch_y), "REAL-DATA GATE", font("mono", 25), WHITE, sa)
                d.ellipse((510 + ox, 1013 + punch_y, 530 + ox, 1033 + punch_y), fill=DOT_PASS + (int(255 * sa * pulse),))
                text(d, (546 + ox, 1024 + punch_y), "Menunggu data riil", font("reg", 29), INK2, sa, anchor="lm")
                text(d, (180 + ox, 1110 + punch_y), "\"Kirim file data aslimu dulu — atau", font("reg", 32), INK, sa, anchor="lm")
                text(d, (180 + ox, 1158 + punch_y), " susun Proposal Bab I-III + Instrumen.\"", font("reg", 32), INK2, sa, anchor="lm")

            elif idx == 1:
                # Step 02: Live DOI Verification + Mendeley MCP
                text(d, (180 + ox, 1010 + punch_y), "DOI: 10.1038/s41586-021-03819-2", font("mono", 28), INK, sa, anchor="lm")
                verified = ease_out_back((lt - 0.75) / 0.4)
                if verified > 0.05:
                    va = sa * clamp(verified)
                    d.rounded_rectangle((180 + ox, 1060 + punch_y, 445 + ox, 1120 + punch_y), radius=30, fill=INK + (int(255 * va),))
                    d.ellipse((206 + ox, 1080 + punch_y, 224 + ox, 1098 + punch_y), fill=DOT_PASS + (int(255 * va),))
                    text(d, (242 + ox, 1091 + punch_y), "VERIFIED · CLEAN", font("mono", 24), WHITE, va, anchor="lm")
                text(d, (180 + ox, 1185 + punch_y), "Mendeley JSON MCP  ->  5 tools aktif (0 API key)", font("reg", 30), INK2, sa, anchor="lm")

            elif idx == 2:
                # Step 03: Animated Pre-Turnitin Gauge dropping 42% -> 3.8%
                drop_p = ease_out_expo((lt - 0.45) / 1.15)
                score = 42.0 - 38.2 * drop_p
                text(d, (180 + ox, 1010 + punch_y), "Estimasi Risiko Kemiripan (Pre-Turnitin)", font("reg", 30), INK2, sa, anchor="lm")
                text(d, (898 + ox, 1010 + punch_y), f"{score:.1f}%", font("bold", 42), INK if score < 12 else DOT_FAIL, sa, anchor="rm")
                # Progress track
                d.rounded_rectangle((180 + ox, 1066 + punch_y, 900 + ox, 1096 + punch_y), radius=15, fill=INK + (int(24 * sa),))
                bar_w = max(28, int(720 * (score / 50.0)))
                bar_col = DOT_PASS if score < 12 else INK
                d.rounded_rectangle((180 + ox, 1066 + punch_y, 180 + bar_w + ox, 1096 + punch_y), radius=15, fill=bar_col + (int(240 * sa),))
                if lt > 1.35:
                    st_a = sa * ease_out_expo((lt - 1.35) / 0.35)
                    text(d, (180 + ox, 1170 + punch_y), "Auto-Rewrite Loop selesai  ·  PASS (<5%)", font("bold", 31), INK, st_a, anchor="lm")
                else:
                    text(d, (180 + ox, 1170 + punch_y), "Memindai 42 boilerplate & OpenAlex 6-gram...", font("mono", 26), INK3, sa, anchor="lm")

            else:
                # Step 04: Publication Typography Lock
                specs = [
                    ("Warna Teks", "#000000 Hitam Murni"),
                    ("Font 4-Slot", "Times New Roman 12pt"),
                    ("Gaya Tabel", "Tabel Terbuka (booktabs)"),
                ]
                for si, (k, v) in enumerate(specs):
                    sy = 1015 + si * 78 + punch_y
                    s_prog = ease_out_expo((lt - (0.35 + si * 0.22)) / 0.35)
                    text(d, (184 + ox, sy), k, font("mono", 27), INK3, sa * s_prog, anchor="lm")
                    text(d, (896 + ox, sy), v, font("bold", 31), INK, sa * s_prog, anchor="rm")

            draw_chip_row(d, 145 + ox, 1320 + punch_y, chips, sa, lt - 0.25)

        # Morphing step indicator dots at bottom
        active = min(3, max(0, int((t - STEP_T0) // STEP_LEN)))
        dx = W // 2 - 92
        for k in range(4):
            if k == active:
                d.rounded_rectangle((dx, 1545 + punch_y, dx + 56, 1561 + punch_y), radius=8, fill=INK + (int(255 * a_hdr),))
                dx += 72
            else:
                d.ellipse((dx, 1545 + punch_y, dx + 16, 1561 + punch_y), fill=INK + (int(65 * a_hdr),))
                dx += 32

    # ============================================================
    # SCENE 04 (21.6 - 25.6s): PROOF IN NUMBERS (STAGGERED GLASS)
    # ============================================================
    if 21.45 < t < 25.75:
        a, dy = life(t, 21.6, 25.55, 0.45, 0.35)
        hb = (275, int(310 + dy) + punch_y, 805, int(416 + dy) + punch_y)
        draw_apple_glass(base, d, hb, a, r=53)
        text(d, (W // 2, int(364 + dy) + punch_y), "Dalam satu paket", font("bold", 46), INK, a)

        stats = [
            (13, "skill spesialis", "Etik KEPK hingga Jurnal Q1 & Paten"),
            (8, "auditor CLI + MCP", "Python stdlib & Mendeley JSON MCP"),
            (0, "API key berbayar", "100% gratis, lokal, & open-source"),
        ]
        for idx, (num, label, sub) in enumerate(stats):
            ai, di = life(t, 21.75 + idx * 0.24, 25.55, 0.5, 0.35)
            y0 = int(535 + idx * 345 + di) + punch_y
            cb = (85, y0, 995, y0 + 295)
            draw_apple_glass(base, d, cb, ai, r=44)
            shown = round(num * ease_out_expo((t - (21.8 + idx * 0.24)) / 0.85))
            text(d, (160, y0 + 152), f"{shown:02d}" if num == 0 else f"{shown}", font("bold", 156), INK, ai, anchor="lm")
            text(d, (410, y0 + 118), label, font("bold", 44), INK, ai, anchor="lm")
            text(d, (410, y0 + 178), sub, font("reg", 31), INK2, ai, anchor="lm")

    # ============================================================
    # SCENE 05 (25.6 - 30.0s): BRIGHT APPLE KEYNOTE FINALE CTA
    # ============================================================
    if t > 25.45:
        lt = t - 25.6
        a_logo = ease_out_expo(lt / 0.55)
        sc = 0.84 + 0.16 * ease_out_back(lt / 0.65, 1.05)
        paste_logo(layer, W // 2, int(590 + punch_y), int(184 * sc), a_logo)

        draw_masked_text(layer, W // 2, 815 + punch_y, "writie", font("bold", 132), INK, (lt - 0.18) / 0.5, 1.0)
        draw_masked_text(layer, W // 2, 922 + punch_y, "Riset jujur. Tulisan rapi.", font("reg", 46), INK2, (lt - 0.38) / 0.5, 1.0)

        # Dark capsule CLI command with animated cursor click + ripple!
        a_pill = ease_out_expo((lt - 0.65) / 0.5)
        py_pill = int(1120 + (1.0 - a_pill) * 32) + punch_y
        cmd_str = "npx skills add qiuuuz/writie --all"
        f_cmd = font("mono", 33)
        tw = d.textlength(cmd_str, font=f_cmd)
        pw, ph = int(tw + 84), 98

        # Click press micro-scale at lt=1.85..2.05
        click_t = lt - 1.85
        press = 0.96 if (0.0 <= click_t < 0.14) else 1.0
        ppw, pph = int(pw * press), int(ph * press)
        d.rounded_rectangle(
            (W // 2 - ppw // 2, py_pill - pph // 2, W // 2 + ppw // 2, py_pill + pph // 2),
            radius=pph // 2,
            fill=INK + (int(255 * a_pill),),
        )
        text(d, (W // 2, py_pill + 2), cmd_str, f_cmd, WHITE, a_pill)

        # Expanding click ripple ring after click
        if 0.05 < click_t < 0.75:
            rp = (click_t - 0.05) / 0.70
            rad = int(14 + ease_out_expo(rp) * 76)
            ra = (1.0 - rp) * 0.55
            d.ellipse((W // 2 + 160 - rad, py_pill + 10 - rad, W // 2 + 160 + rad, py_pill + 10 + rad), outline=INK + (int(255 * ra),), width=3)

        # Animated cursor gliding in to click the pill
        if 1.1 < lt < 3.6:
            cp = ease_out_expo((lt - 1.1) / 0.7)
            cx = int(W // 2 + 340 - 180 * cp)
            cy = int(py_pill + 170 - 160 * cp)
            ca = ease_out_expo((lt - 1.1) / 0.25) * (1.0 - clamp((lt - 3.1) / 0.4))
            draw_cursor(d, cx, cy, 1.0 if press == 1.0 else 0.9, ca)

        a_url = ease_out_expo((lt - 0.95) / 0.5)
        text(d, (W // 2, 1290 + punch_y), "writie-tools.vercel.app", font("bold", 48), INK, a_url)
        text(d, (W // 2, 1362 + punch_y), "Gratis · Open-source · github.com/qiuuuz/writie", font("reg", 30), INK3, a_url)

    # Subtle 30s monochrome progress hairline at bottom
    bar_w = W - 180
    d.rounded_rectangle((90, H - 96, 90 + bar_w, H - 90), radius=3, fill=INK + (28,))
    d.rounded_rectangle((90, H - 96, 90 + int(bar_w * clamp(t / DUR)), H - 90), radius=3, fill=INK + (185,))

    base.paste(layer, (0, 0), layer)
    layer.close()
    return base


# ---------------------------------------------------------------- Layered SFX Synthesis (stdlib)
SR = 44100


def synth_sfx(path: Path):
    n = int(SR * DUR)
    buf = [0.0] * n
    rnd = random.Random(42)

    def add(start: float, dur: float, fn):
        s0 = int(start * SR)
        for i in range(int(dur * SR)):
            k = s0 + i
            if 0 <= k < n:
                buf[k] += fn(i / SR, i)

    def whip_whoosh(start: float, dur: float = 0.52, gain: float = 0.34, up: bool = False):
        st = {"lp": 0.0, "lp2": 0.0}

        def fn(tt, _i):
            x = tt / dur
            fc = 320 + 4800 * (x if up else math.sin(math.pi * x))
            a = 1.0 - math.exp(-2 * math.pi * fc / SR)
            st["lp"] += a * (rnd.uniform(-1, 1) - st["lp"])
            st["lp2"] += 0.025 * (st["lp"] - st["lp2"])
            env = (x ** 2.0) if up else (math.sin(math.pi * x) ** 2)
            return (st["lp"] - st["lp2"]) * env * gain * 2.2

        add(start, dur, fn)

    def click(start: float, gain: float = 0.24, freq: float = 2600):
        add(
            start,
            0.07,
            lambda tt, _i: gain
            * (
                math.sin(2 * math.pi * freq * tt) * math.exp(-tt * 95)
                + 0.4 * math.sin(2 * math.pi * freq * 0.5 * tt) * math.exp(-tt * 60)
            ),
        )

    def thump(start: float, gain: float = 0.52):
        add(
            start,
            0.55,
            lambda tt, _i: gain
            * math.sin(2 * math.pi * (48 * tt + 64 * (1 - math.exp(-tt * 10)) / 10))
            * math.exp(-tt * 7.5),
        )

    def chime(start: float, gain: float = 0.17, dur: float = 2.6):
        partials = [(783.99, 1.0), (1174.66, 0.72), (1567.98, 0.48), (2349.32, 0.25)]
        add(
            start,
            dur,
            lambda tt, _i: gain
            * min(1.0, tt / 0.005)
            * sum(amp * math.sin(2 * math.pi * f * tt) * math.exp(-tt * (2.1 + f / 1600)) for f, amp in partials),
        )

    # Airy bright minimalist pad bed (A major add9)
    notes = [(110.0, 0.042), (164.81, 0.03), (220.0, 0.026), (277.18, 0.02), (329.63, 0.016), (493.88, 0.01)]
    for k in range(n):
        tt = k / SR
        env = min(1.0, tt / 1.4) * min(1.0, (DUR - tt) / 2.0)
        lfo = 0.84 + 0.16 * math.sin(2 * math.pi * 0.24 * tt)
        buf[k] += env * lfo * sum(amp * math.sin(2 * math.pi * f * tt) for f, amp in notes)

    # Scene 01 cues
    whip_whoosh(0.05, 0.55, 0.26)
    click(0.30, 0.18, 2200); click(0.70, 0.18, 2400)
    click(1.25, 0.14, 1800); click(1.50, 0.14, 1800); click(1.75, 0.14, 1800)
    whip_whoosh(2.35, 0.65, 0.28); chime(2.75, 0.10, 1.1)

    # Scene 02 reveal
    whip_whoosh(3.80, 0.65, 0.34); thump(4.20, 0.52)
    click(4.50, 0.18, 2600); click(5.05, 0.16, 2800)

    # Scene 03 four whip-cut steps
    for i in range(4):
        t0 = STEP_T0 + i * STEP_LEN
        whip_whoosh(t0 - 0.18, 0.52, 0.32)
        thump(t0 + 0.02, 0.42)
        if i == 1:
            chime(t0 + 0.78, 0.11, 0.9)  # DOI verified
        elif i == 2:
            for j in range(6):
                click(t0 + 0.50 + j * 0.14, 0.10, 2900)
            chime(t0 + 1.38, 0.12, 1.0)  # Pre-Turnitin PASS
        elif i == 3:
            click(t0 + 0.38, 0.16, 2500); click(t0 + 0.60, 0.16, 2700); click(t0 + 0.82, 0.18, 2900)

    # Scene 04 rolling counters
    whip_whoosh(21.35, 0.65, 0.32); thump(21.62, 0.48)
    for i in range(3):
        t0 = 21.82 + i * 0.24
        for j in range(5):
            click(t0 + j * 0.12, 0.11, 3100)

    # Scene 05 bright finale + cursor click
    whip_whoosh(24.55, 1.1, 0.24, up=True)
    thump(25.62, 0.56); chime(25.68, 0.18, 3.2)
    click(27.45, 0.28, 3200)  # tactile Apple cursor click on CLI pill

    peak = max(abs(v) for v in buf) or 1.0
    pcm = array.array("h")
    for v in buf:
        s = math.tanh(1.15 * v / peak) / math.tanh(1.15) * 0.88
        iv = int(s * 32767)
        pcm.append(iv)
        pcm.append(iv)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def find_ffmpeg(explicit: str | None) -> str:
    if explicit:
        return explicit
    p = shutil.which("ffmpeg")
    if p:
        return p
    hits = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe"))
    if hits:
        return hits[0]
    sys.exit("ffmpeg not found.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", default=None)
    ap.add_argument("--ffmpeg", default=None)
    ap.add_argument("--out", type=Path, default=OUT_DIR / "writie-v4-apple-glass-30s.mp4")
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.preview:
        pdir = OUT_DIR / "preview_v2"
        pdir.mkdir(exist_ok=True)
        for ts in args.preview.split(","):
            t = float(ts)
            render_frame(t).save(pdir / f"v2_{t:05.1f}.png")
            print(f"saved preview {t:.1f}s")
        return 0

    ff = find_ffmpeg(args.ffmpeg)
    wav = OUT_DIR / "writie-v4-apple-glass-sfx.wav"
    print("Synthesizing layered SFX ...")
    synth_sfx(wav)
    print("Rendering 900 bright Apple-glass frames ...")
    cmd = [
        ff, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(wav),
        "-c:v", "libx264", "-preset", "medium", "-threads", "4", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(args.out),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N_FRAMES):
        frame = render_frame(i / FPS)
        proc.stdin.write(frame.tobytes())
        frame.close()
        if i % 30 == 0:
            gc.collect()
        if i % 150 == 0:
            print(f"  frame {i}/{N_FRAMES}", flush=True)
    proc.stdin.close()
    proc.wait()
    print(f"Done -> {args.out}" if proc.returncode == 0 else f"ffmpeg failed ({proc.returncode})")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
