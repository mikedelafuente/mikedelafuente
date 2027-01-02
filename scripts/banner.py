#!/usr/bin/env python3
"""Make the moving banner in banner/ from finished videos (needs ffmpeg and Pillow).

    python3 scripts/banner.py FONT_FOLDER

FONT_FOLDER holds schibsted-grotesk-latin-{600,900}-normal.woff, from @fontsource/schibsted-grotesk.
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONTS = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "banner"
V, R, FPS = Path.home() / "Videos", Path.home() / "repos/mikedelafuente", 12
INK, CREAM, RED, BLUE, YELLOW, PLY, WHITE = "#161616", "#f3ead9", "#cf3319", "#1f5fa8", "#f3b51b", "#dcb588", "#f7f7f4"
# name: file, start in seconds, part of the frame to use (w:h:x:y)
CLIP = {
 "coast": (V / "littoral/littoral-started-going.mp4", 43.6, "1080:1240:0:640"),
 "town": (next(R.glob("*/public/terrarium-loop.mp4")), 0, None),
 "brick": (V / "brickbreak-2026-12-04/diwali-reel-wide.mp4", 9, "1330:900:200:90"),
 "wipe": (R / "poc-ml-wipeout-academy/progress/art-styles/neon-city.mp4", 1.5, "854:360:0:120"),
 "fish": (R / "poc-sim-x1/instagram/goldfish-reel-no-music.mp4", 3.6, "1080:1080:0:560"),
}
font = lambda w, s: ImageFont.truetype(str(FONTS / f"schibsted-grotesk-latin-{w}-normal.woff"), s)

def frames(name, w, h, n):
    f, at, part = CLIP[name]
    vf = (f"crop={part}," if part else "") + f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(at), "-stream_loop", "3", "-i", str(f), "-vf", vf, "-frames:v", str(n),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    got = [Image.frombytes("RGB", (w, h), raw[i:i + w * h * 3]) for i in range(0, len(raw), w * h * 3)]
    assert len(got) == n, (name, len(got)); return got

def wrap(d, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = word
    return lines + [cur]

def door(w, h, colour, ink, title, text, left):
    im = Image.new("RGB", (w, h), colour); d = ImageDraw.Draw(im); y = 18; wide = w > 500
    for t, f in ((title, font(900, 52 if wide else 33)), (text, font(600, 31 if wide else 22))):
        for l in wrap(d, t, f, min(w - 44, 520)): d.text((22, y), l, font=f, fill=ink); y += f.size * 1.14
        y += 6
    r = 15; x = w - 22 - r if left else 22 + r
    d.ellipse((x - r, h - 22 - 2 * r, x + r, h - 22), fill="#0d0b0a"); return im

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

def hero():
    W, H, secs = 1200, 600, 7.5; n = int(secs * FPS)
    cells = [("town", (500, 10, 690, 285), RED, "#fff", "Terrarium Heights", "A miniature town on a tabletop, with about a thousand people going about their day", False),
             ("coast", (10, 305, 230, 285), BLUE, "#fff", "The wild coast", "People washed ashore, working out how to live there", True),
             ("brick", (250, 305, 340, 285), YELLOW, INK, "Brickbreak", "A neon brick breaker where the wall drops in time with the music", False),
             ("wipe", (600, 305, 300, 285), PLY, INK, "Wipeout Academy", "Dirt bike racers that start with random brains", True),
             ("fish", (910, 305, 280, 285), WHITE, INK, "Goldfish", "A fish in a glass bowl, ray traced as it happens", False)]
    base = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(base); d.rectangle((10, 10, 489, 294), fill=CREAM)
    big = font(900, 92); d.text((30, 14), "Hi, I’m", font=big, fill=INK); d.text((30, 98), "Dela.", font=big, fill=RED)
    d.text((33, 214), "I build small worlds", font=font(600, 27), fill=INK); d.text((33, 246), "and let them run.", font=font(600, 27), fill=INK)
    with ThreadPoolExecutor(5) as x: got = list(x.map(lambda c: frames(c[0], c[1][2], c[1][3], n), cells))
    doors = [door(c[1][2], c[1][3], *c[2:]) for c in cells]; out = []
    for i in range(n):
        t, im = i / FPS, base.copy()
        for k, (c, clip, dr) in enumerate(zip(cells, got, doors)):
            x, y, w, h = c[1]; cell = clip[i].copy()
            a = ease((t - 1.1 - .16 * k) / .6) - ease((t - (secs - 1.5) - .12 * k) / .6)
            if a < 1: cell.paste(dr, (round((-1 if c[5] else 1) * a * w), 0))
            im.paste(cell, (x, y))
        out.append(im)
    save("shelf", out, 62); out[n // 2].save(OUT / "shelf-still.jpg", quality=88)

def save(name, fs, q):
    p = OUT / f"{name}.webp"; fs[0].save(p, save_all=True, append_images=fs[1:], duration=round(1000 / FPS), loop=0, quality=q, method=4)
    print(p.name, p.stat().st_size // 1024, "KB")

OUT.mkdir(exist_ok=True)
hero()
