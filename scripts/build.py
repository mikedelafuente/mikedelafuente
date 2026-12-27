#!/usr/bin/env python3
"""Rebuild README.md and shots/ from GitHub and local clones.

    python3 scripts/build.py ~/repos/mikedelafuente      (needs gh, git and Pillow)

A project's picture is the first image in its README. Set a line of text for a project
in SAY; without one, its GitHub description is used.
"""
import json, re, subprocess, sys
from pathlib import Path
from PIL import Image

USER = "mikedelafuente"
CLONES, OUT = Path(sys.argv[1]).expanduser(), Path(__file__).resolve().parent.parent
GROUPS = [("Simulations", ("poc-sim-",)), ("Machine learning", ("poc-ml-",)), ("Games", ("poc-game-jam-", "poc-game-", "brickbreak", "template-bevy")),
          ("Apps", ("app-", "poc-app-")), ("Frameworks and engines", ("poc-fmwk-",))]
# Only repos whose names start with one of the prefixes above are shown. To hide one that would be, name it here.
LEAVE_OUT = {USER}
SAY = {
 "poc-sim-x4": "The wild coast: what would people build if nobody told them how?", "poc-sim-x3": "Terrarium Heights: a miniature city of cars and people on a tabletop",
 "poc-sim-x2": "Robot hands: robot arms playing Jenga and passing a ball", "poc-sim-x1": "Goldfish: a fish, a glass bowl and a drop of ink",
 "poc-sim-simulation-nation": "Real simulations moving to music, made into videos", "poc-sim-sonic-resonance": "Chladni figures: sand on a vibrating plate",
 "poc-sim-swarm": "A pixel world of water, caves and a mage", "poc-ml-mlton": "MLTON: a jointed test dummy learning to be a person", "poc-ml-hugo": "Hugo: prescripted moves, chosen by a learner",
 "poc-ml-wipeout-academy": "AI dirt bike racers that start with random brains", "poc-game-citrus-cycle": "Lemon Legacy: a game about selling lemonade", "poc-game-zonk": "Cubes that bounce, split and merge, in both Zig and Rust",
 "poc-game-looter-miner-incremental": "Motherlode: a side-on mining incremental game", "poc-game-nearkon": "A bullet heaven with a flat look, made in 3D", "poc-game-gloom": "A cozy white noise generator",
 "poc-game-triggerometry": "An incremental adventure", "poc-game-jam-idle-battle": "An idle battle game in Godot", "poc-game-jam-godot-flappy-bird": "Flappy Bird in Godot",
 "poc-game-jam-unity-platformer-crash-course": "A platformer from a Unity crash course", "poc-game-jam-basic-mechanics": "What The Flip: platformer basics in C# and raylib", "poc-game-jam-odin-basic-mechanics": "What The Flip, in Odin",
 "poc-game-dev-odin-learning": "Small platformers for learning Odin", "poc-game-jam-odin-dirp-one": "An isometric scene in Odin and raylib", "poc-game-jam-texture-atlas": "A texture atlas loader for raylib in C#",
 "template-bevy-3d-starter": "A starter for 3D Bevy games", "brickbreak": "A neon brick breaker that moves with the music", "app-snapnote": "Photos of sheet music in, MIDI out",
 "app-fieldbook": "A fast markdown editor for platform notes and diagrams", "poc-app-mentat": "Turns \"I want to learn X\" into a folder of small steps", "poc-app-streamcast": "Stream, record and clip from one app (planning)",
 "poc-fmwk-oberdare": "A small PHP web framework, built to learn how one works", "poc-fmwk-renderful": "UI rendering in Rust, from the pixels up", "poc-fmwk-vok-audio": "Vok: a real-time procedural audio engine",
}
def run(*a): return subprocess.run(a, capture_output=True, text=True, check=True).stdout
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
def picture(name):
    d = CLONES / name
    for md in d.glob("README.md"):
        for a, b in re.findall(r'!\[[^\]]*\]\(([^)]+)\)|<img[^>]*src="([^"]+)"', md.read_text(encoding="utf-8")):
            f = d / (a or b)
            if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg"): return f
    f = d / "tests/golden/board.png"
    return f if name == "poc-fmwk-renderful" and f.is_file() else None
def thumb(name):
    f = picture(name)
    if not f: return None
    a = Image.open(f).convert("RGB"); w, h = 480, 300; wide = a.width / a.height > 1.9
    s = (min if wide else max)(w / a.width, h / a.height)
    a = a.resize((round(a.width * s), round(a.height * s)), Image.LANCZOS if s < 1 else Image.NEAREST)
    if wide:  # keep all of a very wide picture, on its own background colour
        b = Image.new("RGB", (w, h), a.getpixel((2, a.height - 3))); b.paste(a, ((w - a.width) // 2, (h - a.height) // 2)); a = b
    x, y = (a.width - w) // 2, (a.height - h) // 2
    (OUT / "shots").mkdir(exist_ok=True); a.crop((x, y, x + w, y + h)).save(OUT / "shots" / (name + ".jpg"), quality=84); return f"shots/{name}.jpg"
def last(name):
    try: return run("git", "-C", str(CLONES / name), "log", "-1", "--format=%as", "--invert-grep", "--grep=add a screenshot to the README")[:7]
    except subprocess.CalledProcessError: return ""
repos = [r for r in json.loads(run("gh", "repo", "list", USER, "--limit", "1000", "--json", "name,description,primaryLanguage,isFork")) if r["name"] not in LEAVE_OUT]
for old in (OUT / "shots").glob("*.jpg"): old.unlink()
groups = {g: [] for g, _ in GROUPS}; left_out = []
for r in repos:
    n = r["name"]; g = next((g for g, pre in GROUPS if any(n.startswith(p) for p in pre)), None)
    if not g: left_out.append(n); continue  # fits no group: not on the page
    groups[g].append({"n": n, "say": (SAY.get(n) or (r["description"] or "").strip()) + (" (fork)" if r["isFork"] else ""), "lang": (r["primaryLanguage"] or {}).get("name", ""), "when": last(n), "pic": None if r["isFork"] else thumb(n)})
YT = "https://youtu.be/"
# question, repo, name, where to watch it, moving picture in motion/ (or None: use the still from shots/)
FEATURED = [
 ("What would people build if nobody told them how?", "poc-sim-x4", "The wild coast", YT + "qWpIaqi1yF4", "coast"),
 ("What do a thousand tiny people do when nobody tells them where to go?", "poc-sim-x3", "Terrarium Heights", YT + "rve9k6LjFhM", "town"),
 ("What if the wall dropped in time with the music?", "brickbreak", "Brickbreak", YT + "xg-Yr7Gx4sU", "brick"),
 ("Can dirt bikes learn to race if nobody tells them what a bike is?", "poc-ml-wipeout-academy", "Wipeout Academy", "https://www.instagram.com/p/Dg3eAd2CYn5/", "wipe"),
 ("How alive can a goldfish look when every ray of light is worked out?", "poc-sim-x1", "Goldfish", YT + "trR4HYz8BZU", "fish"),
 ("Can a body with a blank mind learn to walk?", "poc-ml-mlton", "MLTON", YT + "IjG1vxHi_Xk", None),
 ("What do a million simulated grains do when the beat drops?", "poc-sim-simulation-nation", "Sand and silk", YT + "ap_UuDYz5CA", None),
 ("What does a musical note look like in sand?", "poc-sim-sonic-resonance", "Chladni figures", YT + "bXDJ2n-J4Kk", None),
 ("What if a screensaver could hear the room?", "poc-sim-screenfx", "Screensaver worlds", YT + "yVDDTTSeP3Y", None),
]
def moving(name, alt, still="-still.jpg"):  # people who ask for less motion get a still picture
    return (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="motion/{name}{still}">'
            f'<img src="motion/{name}.webp" width="100%" alt="{esc(alt)}"></picture>')
def rows(cells):
    out = ["<table>"]
    for i in range(0, len(cells), 3):
        out += ["<tr>"] + [f'<td width="33%" valign="top">{c}</td>' for c in cells[i:i + 3] + [""] * (3 - len(cells[i:i + 3]))] + ["</tr>"]
    return out + ["</table>", ""]
md = [moving("shelf", "Hi, I'm Dela. I build small worlds and let them run. A shelf of coloured doors slides open on a tiny town, a beach, a neon brick breaker, racing bikes and a goldfish."), "",
      "Simulations, games and creatures that learn to move, mostly made in Rust. Each one starts with a question. "
      "Pick a picture to watch what happened, or see the rest at **[weekendproject.app](https://weekendproject.app)**.", ""]
md += rows([f'<a href="{w}">' + (moving(m, name) if m else f'<img src="shots/{n}.jpg" width="100%" alt="{esc(name)}">') +
            f'</a><br><b>{esc(q)}</b><br><sub>{name} · <a href="{w}">Watch</a> · <a href="https://github.com/{USER}/{n}">Code</a></sub>' for q, n, name, w, m in FEATURED])
md += ["## The whole shelf", "", f"All {sum(map(len, groups.values()))} projects, newest first. Open a door. Most of the repos are private, so their links work only for me.", ""]
for g, v in groups.items():
    if not v: continue
    v.sort(key=lambda p: p["when"], reverse=True); pics = [p for p in v if p["pic"]]; rest = [p for p in v if not p["pic"]]
    md += [f"<details>", f"<summary><b>{g}</b> ({len(v)})</summary>", "<br>", ""]
    def small(p): return " · ".join(x for x in (p["lang"], p["when"]) if x)
    def link(p): return f'<a href="https://github.com/{USER}/{p["n"]}">'
    if pics: md += rows([f'{link(p)}<img src="{p["pic"]}" width="100%" alt="{esc(p["n"])}"></a><br><b>{link(p)}{p["n"]}</a></b><br>{esc(p["say"])}<br><sub>{small(p)}</sub>' for p in pics])
    if rest: md += [f"- [{p['n']}](https://github.com/{USER}/{p['n']}): {p['say']} <sub>{small(p)}</sub>" for p in rest] + [""]
    md += ["</details>", ""]
md += ["<sub>People in these worlds move like real ones, thanks to the [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu) (created with funding from NSF EIA-0196217) and "
       "[100STYLE](https://www.ianxmason.com/100style/) by Ian Mason, Sebastian Starke and Taku Komura ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed).</sub>", ""]
(OUT / "README.md").write_text("\n".join(md), encoding="utf-8")
print(sum(map(len, groups.values())), "projects,", sum(bool(p["pic"]) for v in groups.values() for p in v), "with pictures")
print("not on the page:", left_out)
shown = [p for v in groups.values() for p in v]
print("using the GitHub description (no line in SAY):", [p["n"] for p in shown if p["n"] not in SAY])
print("no picture:", [p["n"] for p in shown if not p["pic"]])
print("in SAY or FEATURED but not on the page:", sorted((set(SAY) | {f[1] for f in FEATURED}) - {p["n"] for p in shown}))
