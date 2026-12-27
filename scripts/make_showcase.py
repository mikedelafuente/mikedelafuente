#!/usr/bin/env python3
"""Write a project's .showcase folder, to the rules in SHOWCASE.md (needs Pillow, and ffmpeg for --video).

    python3 scripts/make_showcase.py REPO_FOLDER --title T --group game --summary S --picture shot.png
        [--question Q --watch URL] [--video clip.mp4 --start 12 --seconds 3.5 --crop W:H:X:Y]

It only writes the files that its options ask for. It commits nothing.
To record the video from the project itself, see record_demo.py.
"""
import argparse, json, subprocess
from pathlib import Path
from PIL import Image
from build import GROUPS, MOTION, MOTION_MAX, THUMB, THUMB_MAX

def thumbnail(src, out):
    a = Image.open(src).convert("RGB"); (w, h) = THUMB; wide = a.width / a.height > 1.9
    s = (min if wide else max)(w / a.width, h / a.height)
    a = a.resize((max(1, round(a.width * s)), max(1, round(a.height * s))), Image.LANCZOS if s < 1 else Image.NEAREST)
    if wide:  # keep all of a very wide picture, on its own background colour
        b = Image.new("RGB", (w, h), a.getpixel((2, a.height - 3))); b.paste(a, ((w - a.width) // 2, (h - a.height) // 2)); a = b
    x, y = (a.width - w) // 2, (a.height - h) // 2; a = a.crop((x, y, x + w, y + h))
    for q in range(86, 40, -6):
        a.save(out, quality=q, optimize=True)
        if out.stat().st_size <= THUMB_MAX: return
    raise SystemExit(f"{out} is too big")

def motion(src, start, crop, out, seconds=3.5, fps=12, x=8):  # the end fades into the beginning, so the loop has no jump
    w, h = MOTION; n = round(seconds * fps)
    vf = (f"crop={crop}," if crop else "") + f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(start), "-i", src, "-vf", vf, "-frames:v", str(n + x),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fs = [Image.frombytes("RGB", MOTION, raw[i:i + w * h * 3]) for i in range(0, len(raw), w * h * 3)]
    if len(fs) < n + x: raise SystemExit("the video ends too soon after --start")
    fs = [Image.blend(fs[n + i], fs[i], (i + 1) / (x + 1)) for i in range(x)] + fs[x:n]
    for q in (60, 50, 40, 30, 22):
        fs[0].save(out, save_all=True, append_images=fs[1:], duration=round(1000 / fps), loop=0, quality=q, method=4)
        if out.stat().st_size <= MOTION_MAX: return
    raise SystemExit(f"{out} is too big: choose a calmer part of the video")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("repo", type=Path); p.add_argument("--group", choices=GROUPS)
    for o in ("title", "summary", "question", "watch", "picture", "video", "crop"): p.add_argument("--" + o)
    p.add_argument("--start", type=float, default=0); p.add_argument("--seconds", type=float, default=3.5); a = p.parse_args()
    d = a.repo / ".showcase"; d.mkdir(exist_ok=True)
    if a.title or a.group or a.summary:
        if not (a.title and a.group and a.summary): p.error("--title, --group and --summary go together")
        lines = ["# This file puts the project on my GitHub profile page. Delete it to take the project off.",
                 "# The rules are in SHOWCASE.md in https://github.com/mikedelafuente/mikedelafuente", ""]
        lines += [f"{k} = {json.dumps(getattr(a, k), ensure_ascii=False)}" for k in ("title", "group", "summary", "question", "watch") if getattr(a, k)]
        (d / "project.toml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if a.picture: thumbnail(a.picture, d / "thumbnail.jpg")
    if a.video: motion(a.video, a.start, a.crop, d / "motion.webp", a.seconds)
