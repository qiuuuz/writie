#!/usr/bin/env python3
"""writie 30s portrait promo renderer (1080x1920, 30 fps, H.264 + AAC SFX).

Apple-style clean glass layout, monochrome UI (only the 3D artwork carries color).
Requires: Pillow + ffmpeg on PATH (or --ffmpeg <path>).

Usage:
    python promo/render_promo.py                      # full render -> promo/writie-30s-portrait.mp4
    python promo/render_promo.py --preview 2,7,11,23,28   # save PNG stills only
"""
from __future__ import annotations

import argparse
import array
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

INK = (29, 29, 31)        # Apple #1D1D1F
INK2 = (110, 110, 115)    # #6E6E73
INK3 = (134, 134, 139)    # #86868B
PAPER = (245, 245, 247)   # #F5F5F7

FONT_DIR = ASSETS / "fonts"
MONO_PATH = Path(r"C:\Windows\Fonts\consola.ttf")


@lru_cache(maxsize=None)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    files = {
        "bold": FONT_DIR / "Helvetica-Bold.ttf",
        "reg": FONT_DIR / "Helvetica-Regular.ttf",
        "light": FONT_DIR / "Helvetica-Light.ttf",
    }
    if kind == "mono":
        path = MONO_PATH if MONO_PATH.exists() else files["reg"]
    else:
        path = files[kind]
    return ImageFont.truetype(str(path), size)


# ---------------------------------------------------------------- easing
def clamp(x: float) -> float:
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ease_out(x: float) -> float:
    return 1 - (1 - clamp(x)) ** 3


def ease_io(x: float) -> float:
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def life(t: float, t_in: float, t_out: float, fade: float = 0.5) -> tuple[float, float]:
    """Return (alpha, rise_offset_px) for an element living between t_in and t_out."""
    a_in = ease_out((t - t_in) / fade)
    a_out = ease_io((t - (t_out - fade * 0.8)) / (fade * 0.8))
    return a_in * (1 - a_out), (1 - a_in) * 42 - a_out * 18


# ---------------------------------------------------------------- assets
def load_assets():
    full = Image.open(ROOT / "docs" / "assets" / "writie-web-preview.jpg").convert("RGB")
    fw, fh = full.size
    # Keep only the 3D book + library area (drop the outdated web UI text on the left)
    shot = full.crop((int(fw * 0.50), int(fh * 0.12), int(fw * 0.955), int(fh * 0.95)))
    # Blurred, muted backdrop from the real 3D library render (cover-fit, 12% oversize for Ken Burns)
    bw, bh = int(W * 1.12), int(H * 1.12)
    s = max(bw / shot.width, bh / shot.height)
    big = shot.resize((int(shot.width * s), int(shot.height * s)), Image.LANCZOS)
    cx = int(big.width * 0.5)
    left = max(0, min(big.width - bw, cx - bw // 2))
    top = (big.height - bh) // 2
    bg = big.crop((left, top, left + bw, top + bh)).filter(ImageFilter.GaussianBlur(70))
    bg = Image.blend(bg, Image.new("RGB", bg.size, PAPER), 0.34)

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
    return shot, bg, logo


SHOT, BG, LOGO = load_assets()


@lru_cache(maxsize=64)
def round_mask(w: int, h: int, r: int) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    return m


@lru_cache(maxsize=64)
def shadow(w: int, h: int, r: int, spread: int = 60, strength: int = 46) -> Image.Image:
    sh = Image.new("L", (w + spread * 2, h + spread * 2), 0)
    ImageDraw.Draw(sh).rounded_rectangle((spread, spread + 18, spread + w, spread + h + 18), radius=r, fill=strength)
    return sh.filter(ImageFilter.GaussianBlur(spread / 2.2))


@lru_cache(maxsize=16)
def logo_sized(size: int) -> Image.Image:
    lw, lh = LOGO.size
    s = size / max(lw, lh)
    return LOGO.resize((max(1, int(lw * s)), max(1, int(lh * s))), Image.LANCZOS)


def scale_alpha(img_l: Image.Image, a: float) -> Image.Image:
    if a >= 0.999:
        return img_l
    return img_l.point(lambda v: int(v * a))


# ---------------------------------------------------------------- drawing primitives
def glass(base: Image.Image, box, a: float, r: int = 44, tint: float = 0.72):
    if a <= 0.01:
        return
    x0, y0, x1, y1 = (int(v) for v in box)
    w, h = x1 - x0, y1 - y0
    sh = shadow(w, h, r)
    black = Image.new("RGB", sh.size, (0, 0, 0))
    base.paste(black, (x0 - 60, y0 - 60), scale_alpha(sh, a))
    region = base.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(22))
    region = Image.blend(region, Image.new("RGB", (w, h), (255, 255, 255)), tint)
    base.paste(region, (x0, y0), scale_alpha(round_mask(w, h, r), a))


def hairline(layer_draw: ImageDraw.ImageDraw, box, a: float, r: int = 44):
    if a > 0.01:
        layer_draw.rounded_rectangle(box, radius=r, outline=(255, 255, 255, int(210 * a)), width=2)


def text(d: ImageDraw.ImageDraw, xy, s: str, f, color, a: float, anchor: str = "mm"):
    if a > 0.01:
        d.text(xy, s, font=f, fill=color + (int(255 * a),), anchor=anchor)


def paste_logo(layer: Image.Image, cx: int, cy: int, size: int, a: float):
    if a <= 0.01:
        return
    lg = logo_sized(size)
    if a < 0.999:
        lg = lg.copy()
        lg.putalpha(scale_alpha(lg.getchannel("A"), a))
    layer.alpha_composite(lg, (cx - lg.width // 2, cy - lg.height // 2))


def chip_row(d: ImageDraw.ImageDraw, x: int, y: int, items, a: float):
    f = font("mono", 28)
    for it in items:
        tw = d.textlength(it, font=f)
        d.rounded_rectangle((x, y, x + tw + 44, y + 58), radius=29, outline=INK + (int(70 * a),), width=2)
        text(d, (x + 22, y + 30), it, f, INK, a, anchor="lm")
        x += int(tw + 44 + 14)


def pill_dark(d: ImageDraw.ImageDraw, cx: int, cy: int, s: str, f, a: float):
    tw = d.textlength(s, font=f)
    pw, ph = tw + 76, 96
    d.rounded_rectangle((cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2), radius=ph / 2, fill=INK + (int(255 * a),))
    text(d, (cx, cy + 2), s, f, (255, 255, 255), a)


# ---------------------------------------------------------------- scenes
STEPS = [
    ("01", "Minta data riil dulu", ["AI berhenti & meminta data", "penelitianmu sebelum menulis."], ["CSV", "XLSX", "SPSS"]),
    ("02", "Cari referensi nyata", ["Setiap sitasi diverifikasi", "lewat DOI, bukan dikarang."], ["OpenAlex", "Crossref", "Mendeley"]),
    ("03", "Tulis & audit otomatis", ["Cek statistik, gaya bahasa,", "dan kemiripan sebelum kirim."], ["statcheck", "Pre-Turnitin"]),
    ("04", "Ekspor siap kumpul", ["Hitam #000000, Times New Roman,", "tabel terbuka. Tanpa warna liar."], ["Word", "LaTeX", "Quarto"]),
]
STEP_T0, STEP_LEN = 9.6, 3.0


def background(t: float) -> Image.Image:
    z = 1.12 - 0.12 * clamp((t - 4.0) / 22.0)
    cw, ch = int(W * z), int(H * z)
    ox = (BG.width - cw) // 2 + int(math.sin(t * 0.18) * 18)
    oy = (BG.height - ch) // 2
    frame = BG.crop((ox, oy, ox + cw, oy + ch)).resize((W, H), Image.BILINEAR)
    white = max(1 - ease_io((t - 4.0) / 0.8), ease_io((t - 25.2) / 0.7))
    if white >= 0.999:
        return Image.new("RGB", (W, H), PAPER)
    if white > 0.001:
        frame = Image.blend(frame, Image.new("RGB", (W, H), PAPER), white)
    return frame


def render(t: float) -> Image.Image:
    base = background(t)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    # ---- S1 Hook (0 - 4.2)
    if t < 4.4:
        a, dy = life(t, 0.15, 4.2, 0.6)
        paste_logo(layer, W // 2, int(300 + dy), 92, a)
        a1, d1 = life(t, 0.35, 4.2)
        text(d, (W // 2, 820 + d1), "Menulis karya ilmiah", font("bold", 90), INK, a1)
        a2, d2 = life(t, 0.95, 4.2)
        text(d, (W // 2, 925 + d2), "tanpa halusinasi.", font("bold", 90), INK3, a2)
        a3, d3 = life(t, 1.7, 4.2)
        text(d, (W // 2, 1060 + d3), "Referensi nyata. Data riil. Format rapi.", font("reg", 40), INK2, a3)

    # ---- S2 What is writie (4.2 - 9.6)
    if 4.0 < t < 9.8:
        a, dy = life(t, 4.35, 9.6, 0.6)
        hb = (300, int(250 + dy), 780, int(370 + dy))
        glass(base, hb, a, r=60)
        hairline(d, hb, a, r=60)
        paste_logo(layer, 412, int(310 + dy), 62, a)
        text(d, (470, 312 + dy), "writie", font("bold", 60), INK, a, anchor="lm")

        a2, dy2 = life(t, 4.6, 9.6, 0.7)
        if a2 > 0.01:
            cw, chh = 940, 600
            prog = clamp((t - 4.6) / 5.0)
            zoom = 1.0 + 0.06 * prog
            sw = int(SHOT.width / zoom)
            shh = int(sw * chh / cw)
            sx = (SHOT.width - sw) // 2
            sy = int((SHOT.height - shh) * (0.62 - 0.12 * prog))
            card = SHOT.crop((sx, sy, sx + sw, sy + shh)).resize((cw, chh), Image.LANCZOS)
            x0, y0 = 70, int(470 + dy2)
            sh = shadow(cw, chh, 40, 60, 60)
            base.paste(Image.new("RGB", sh.size, (0, 0, 0)), (x0 - 60, y0 - 60), scale_alpha(sh, a2))
            base.paste(card, (x0, y0), scale_alpha(round_mask(cw, chh, 40), a2))

        a3, dy3 = life(t, 5.1, 9.6, 0.6)
        cb = (70, int(1120 + dy3), 1010, int(1600 + dy3))
        glass(base, cb, a3)
        hairline(d, cb, a3)
        text(d, (130, 1205 + dy3), "Apa itu writie?", font("bold", 62), INK, a3, anchor="lm")
        for i, line in enumerate(["13 skill AI agent yang bekerja", "seperti profesor pembimbing:", "skripsi, jurnal, hibah, hingga paten."]):
            text(d, (130, 1290 + i * 54 + dy3), line, font("reg", 40), INK2, a3, anchor="lm")
        text(d, (130, 1515 + dy3), "Antigravity · Claude Code · Cursor · Codex", font("mono", 28), INK3, a3, anchor="lm")

    # ---- S3 How it works (9.6 - 21.6)
    if 9.4 < t < 21.8:
        a, dy = life(t, 9.6, 21.6, 0.5)
        hb = (270, int(330 + dy), 810, int(440 + dy))
        glass(base, hb, a, r=55)
        hairline(d, hb, a, r=55)
        text(d, (W // 2, 386 + dy), "Cara kerja writie", font("bold", 46), INK, a)

        for i, (num, title, desc, chips) in enumerate(STEPS):
            t_in = STEP_T0 + i * STEP_LEN
            t_out = t_in + STEP_LEN
            if not (t_in - 0.1 < t < t_out + 0.1):
                continue
            ai = ease_out((t - t_in) / 0.55)
            ao = ease_io((t - (t_out - 0.4)) / 0.4) if i < len(STEPS) - 1 else ease_io((t - 21.2) / 0.4)
            sa = ai * (1 - ao)
            ox = int((1 - ai) * 140 - ao * 140)
            cb = (90 + ox, 640, 990 + ox, 1300)
            glass(base, cb, sa)
            hairline(d, cb, sa)
            text(d, (150 + ox, 760), num, font("light", 130), INK3, sa, anchor="lm")
            text(d, (150 + ox, 905), title, font("bold", 64), INK, sa, anchor="lm")
            for j, line in enumerate(desc):
                text(d, (150 + ox, 995 + j * 54), line, font("reg", 39), INK2, sa, anchor="lm")
            chip_row(d, 150 + ox, 1160, chips, sa)

        active = min(3, max(0, int((t - STEP_T0) // STEP_LEN)))
        x = W // 2 - 90
        for k in range(4):
            if k == active:
                d.rounded_rectangle((x, 1398, x + 48, 1414), radius=8, fill=INK + (int(255 * a),))
                x += 64
            else:
                d.ellipse((x, 1398, x + 16, 1414), fill=INK + (int(70 * a),))
                x += 32

    # ---- S4 Proof stats (21.6 - 25.6)
    if 21.4 < t < 25.8:
        a, dy = life(t, 21.6, 25.5, 0.5)
        hb = (290, int(380 + dy), 790, int(490 + dy))
        glass(base, hb, a, r=55)
        hairline(d, hb, a, r=55)
        text(d, (W // 2, 436 + dy), "Dalam satu paket", font("bold", 46), INK, a)
        stats = [(13, "skill spesialis"), (8, "auditor CLI otomatis"), (0, "API key berbayar")]
        for i, (n, label) in enumerate(stats):
            ai, di = life(t, 21.85 + i * 0.3, 25.5, 0.5)
            y0 = int(620 + i * 330 + di)
            cb = (90, y0, 990, y0 + 290)
            glass(base, cb, ai)
            hairline(d, cb, ai)
            shown = round(n * ease_out((t - (21.85 + i * 0.3)) / 0.9))
            text(d, (160, y0 + 148), f"{shown}", font("bold", 170), INK, ai, anchor="lm")
            text(d, (450, y0 + 150), label, font("reg", 44), INK2, ai, anchor="lm")

    # ---- S5 CTA (25.6 - 30)
    if t > 25.4:
        a, dy = life(t, 25.7, 31.0, 0.6)
        paste_logo(layer, W // 2, int(640 + dy), 190, a)
        a1, d1 = life(t, 25.95, 31.0)
        text(d, (W // 2, 870 + d1), "writie", font("bold", 130), INK, a1)
        a2, d2 = life(t, 26.25, 31.0)
        text(d, (W // 2, 975 + d2), "Riset jujur. Tulisan rapi.", font("reg", 46), INK2, a2)
        a3, d3 = life(t, 26.7, 31.0)
        pill_dark(d, W // 2, int(1150 + d3), "npx skills add qiuuuz/writie", font("mono", 36), a3)
        a4, d4 = life(t, 27.1, 31.0)
        text(d, (W // 2, 1290 + d4), "writie-tools.vercel.app", font("bold", 46), INK, a4)
        text(d, (W // 2, 1360 + d4), "Gratis · Open-source · github.com/qiuuuz/writie", font("reg", 30), INK3, a4)

    out = base.convert("RGBA")
    out.alpha_composite(layer)
    return out.convert("RGB")


# ---------------------------------------------------------------- SFX synthesis (stdlib only)
SR = 44100


def synth_sfx(path: Path):
    n = int(SR * DUR)
    buf = [0.0] * n
    rnd = random.Random(7)

    def add(start: float, dur: float, fn):
        s0 = int(start * SR)
        for i in range(int(dur * SR)):
            k = s0 + i
            if 0 <= k < n:
                buf[k] += fn(i / SR, i)

    def whoosh(start: float, dur: float = 0.75, gain: float = 0.32, up: bool = False):
        state = {"lp": 0.0, "lp2": 0.0}

        def fn(tt, _i):
            x = tt / dur
            fc = 250 + 4200 * (x if up else math.sin(math.pi * x))
            alpha = 1 - math.exp(-2 * math.pi * fc / SR)
            state["lp"] += alpha * (rnd.uniform(-1, 1) - state["lp"])
            state["lp2"] += 0.02 * (state["lp"] - state["lp2"])
            env = math.sin(math.pi * x) ** 2 if not up else x ** 2.2
            return (state["lp"] - state["lp2"]) * env * gain * 2.2
        add(start, dur, fn)

    def tick(start: float, gain: float = 0.22, f: float = 2300):
        add(start, 0.09, lambda tt, _i: gain * (math.sin(2 * math.pi * f * tt) * math.exp(-tt * 85)
                                               + 0.45 * math.sin(2 * math.pi * f * 0.5 * tt) * math.exp(-tt * 55)))

    def thump(start: float, gain: float = 0.55):
        add(start, 0.7, lambda tt, _i: gain * math.sin(2 * math.pi * (46 * tt + 60 * (1 - math.exp(-tt * 9)) / 9)) * math.exp(-tt * 6.5))

    def chime(start: float, gain: float = 0.16):
        partials = [(783.99, 1.0), (1174.66, 0.7), (1567.98, 0.5), (2349.32, 0.28)]
        add(start, 2.8, lambda tt, _i: gain * min(1, tt / 0.006) * sum(a * math.sin(2 * math.pi * f * tt) * math.exp(-tt * (2.0 + f / 1500)) for f, a in partials))

    # Ambient pad bed (A major add9), gentle LFO, fade in/out
    notes = [(110.0, 0.05), (164.81, 0.035), (220.0, 0.03), (277.18, 0.022), (329.63, 0.018), (493.88, 0.01)]
    for k in range(n):
        tt = k / SR
        env = min(1, tt / 1.8) * min(1, (DUR - tt) / 2.2)
        lfo = 0.82 + 0.18 * math.sin(2 * math.pi * 0.21 * tt)
        buf[k] += env * lfo * sum(a * math.sin(2 * math.pi * f * tt) for f, a in notes)

    # Scene cues
    whoosh(0.1); tick(0.4); tick(1.0); tick(1.75, 0.16)
    whoosh(3.95, 0.9); thump(4.4)
    tick(4.65, 0.18); tick(5.15, 0.18)
    whoosh(9.35, 0.8); thump(9.65, 0.45)
    for i in range(4):
        whoosh(STEP_T0 + i * STEP_LEN - 0.2, 0.65, 0.26)
        tick(STEP_T0 + i * STEP_LEN + 0.25, 0.2, 2600)
    whoosh(21.35, 0.8); thump(21.65, 0.5)
    for i in range(3):
        t0 = 21.85 + i * 0.3
        for j in range(6):
            tick(t0 + j * 0.13, 0.11, 3000)
    whoosh(24.4, 1.25, 0.22, up=True)
    thump(25.7, 0.6); chime(25.75)
    tick(26.75, 0.16); tick(27.15, 0.14)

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


# ---------------------------------------------------------------- main
def find_ffmpeg(explicit: str | None) -> str:
    if explicit:
        return explicit
    p = shutil.which("ffmpeg")
    if p:
        return p
    hits = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe"))
    if hits:
        return hits[0]
    sys.exit("ffmpeg not found. Install it (winget install Gyan.FFmpeg) or pass --ffmpeg <path>.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", default=None, help="Comma-separated timestamps (s) to save as PNG stills")
    ap.add_argument("--ffmpeg", default=None)
    ap.add_argument("--out", type=Path, default=OUT_DIR / "writie-30s-portrait.mp4")
    args = ap.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.preview:
        pdir = OUT_DIR / "preview"
        pdir.mkdir(exist_ok=True)
        for ts in args.preview.split(","):
            t = float(ts)
            render(t).save(pdir / f"frame_{t:05.1f}.png")
            print(f"saved preview {t:.1f}s")
        return 0

    ff = find_ffmpeg(args.ffmpeg)
    wav = OUT_DIR / "writie-30s-sfx.wav"
    print("Synthesizing SFX ...")
    synth_sfx(wav)
    print("Rendering frames ...")
    cmd = [ff, "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(wav),
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(args.out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N_FRAMES):
        proc.stdin.write(render(i / FPS).tobytes())
        if i % 90 == 0:
            print(f"  frame {i}/{N_FRAMES}")
    proc.stdin.close()
    proc.wait()
    print(f"Done -> {args.out}" if proc.returncode == 0 else f"ffmpeg failed ({proc.returncode})")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
