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
          ("Apps", ("app-", "poc-app-")), ("Frameworks and engines", ("poc-fmwk-",)),
          ("Websites", ("weekendproject-app", "delamoon", "mixtherbs")), ("Web projects", ("poc-web-",)), ("Dotfiles", ("dotfiles-",)), ("Everything else", ("",))]
SKIP = re.compile("stoa|^" + USER + "$")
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
 "weekendproject-app": "The shelf where I keep my experiments", "delamoon-dot-com": "The dela Moon site", "mixtherbs": "A site for ayurvedic formulas",
 "poc-web-drip-complex": "Ordering for quick-service restaurants, in .NET", "poc-web-csharp-drip": "An earlier point of sale for small businesses", "poc-web-tend": "A point of sale in C#", "poc-web-go-tend": "Tend: a point of sale for quick-service shops, in Go",
 "poc-web-trellis": "A restaurant ordering platform in Go", "poc-web-waymark": "An access ledger for organizations", "poc-web-tazi": "Sign in and save short text entries, with Go and HTMX", "poc-web-yap": "Yet Another Project: a Go API",
 "poc-web-learn-laravel": "Learning PHP on the way to Laravel", "poc-web-learning-go": "Learning Go with HTMX", "poc-web-laravel-blacktop": "Blacktop: taking payments should be child's play", "poc-web-vibemail": "A Flask app with logins",
 "poc-web-go-sample-bookstore": "A sample bookstore in Go", "poc-web-nexa": "A web backend in C#", "poc-web-use-kiro-dev": "Trying out kiro.dev with a kanban board", "poc-web-shed-jewel": "Shed jewel: the first try, in Remix",
 "poc-web-shed-jewel-web": "Shed jewel: on-call schedules for small teams", "docs-notes": "Notes", "docs-sample-engineering-handbook": "A sample engineering handbook", "util-csv2postgres": "Imports CSV files into PostgreSQL",
 "pihole-list": "Block lists for Pi-hole", "archive": "Old projects, kept in one place",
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
repos = [r for r in json.loads(run("gh", "repo", "list", USER, "--limit", "1000", "--json", "name,description,primaryLanguage,isFork")) if not SKIP.search(r["name"])]
groups = {g: [] for g, _ in GROUPS}
for r in repos:
    n = r["name"]; g = next(g for g, pre in GROUPS if any(n.startswith(p) for p in pre))
    groups[g].append({"n": n, "say": (SAY.get(n) or (r["description"] or "").strip()) + (" (fork)" if r["isFork"] else ""), "lang": (r["primaryLanguage"] or {}).get("name", ""), "when": last(n), "pic": None if r["isFork"] else thumb(n)})
md = ["# Hi, I'm Dela", "", "I make simulations, games, machine learning experiments and web apps. The best of them are at [weekendproject.app](https://weekendproject.app).", "",
      "All my projects are below, newest first in each group. Most of the repos are private, so their links open only for me.", "",
      " · ".join(f"[{g}](#{g.lower().replace(' ', '-')}) ({len(v)})" for g, v in groups.items() if v), ""]
for g, v in groups.items():
    if not v: continue
    v.sort(key=lambda p: p["when"], reverse=True); pics = [p for p in v if p["pic"]]; rest = [p for p in v if not p["pic"]]
    md += [f"## {g}", ""]
    if pics:
        md.append("<table>")
        for i in range(0, len(pics), 3):
            md.append("<tr>")
            for p in pics[i:i + 3]:
                u = f"https://github.com/{USER}/{p['n']}"; small = " · ".join(x for x in (p["lang"], p["when"]) if x)
                md.append(f'<td width="33%" valign="top"><a href="{u}"><img src="{p["pic"]}" width="100%" alt="{esc(p["n"])}"></a><br><b><a href="{u}">{p["n"]}</a></b><br>{esc(p["say"])}<br><sub>{small}</sub></td>')
            md += ['<td width="33%"></td>'] * (3 - len(pics[i:i + 3]))
            md.append("</tr>")
        md += ["</table>", ""]
    if rest:
        md += [f"- [{p['n']}](https://github.com/{USER}/{p['n']}){': ' + p['say'] if p['say'] else ''} <sub>{' · '.join(x for x in (p['lang'], p['when']) if x)}</sub>" for p in rest] + [""]
(OUT / "README.md").write_text("\n".join(md), encoding="utf-8")
print(len(repos), "projects,", sum(bool(p["pic"]) for v in groups.values() for p in v), "with pictures")
print("no text:", [p["n"] for v in groups.values() for p in v if not p["say"]])
