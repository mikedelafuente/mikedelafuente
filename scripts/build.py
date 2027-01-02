#!/usr/bin/env python3
"""Rebuild README.md, shots/ and motion/ from the .showcase folder of every repo that has one.

    python3 scripts/build.py      (needs gh and Pillow)

Everything is read from the default branch on GitHub, so no repo has to be on this computer.
SHOWCASE.md has the rules for what a .showcase folder holds.
"""
import hashlib, io, json, re, subprocess, sys, tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

USER = "mikedelafuente"
OUT = Path(__file__).resolve().parent.parent
GROUPS = {"simulation": "Simulations", "machine-learning": "Machine learning", "game": "Games", "app": "Apps", "framework": "Frameworks and engines"}
THUMB, THUMB_MAX, MOTION, MOTION_MAX = (800, 500), 200_000, (800, 500), 2_000_000
SMALL = (400, 250)  # the page shows a loop at this size, so that it loads quickly; a click opens the full one
# The big tiles at the top, in this order. Each needs a watch link in its project.toml.
FEATURED = ["poc-sim-x4", "poc-sim-x3", "brickbreak", "poc-ml-wipeout-academy", "poc-sim-x1", "poc-ml-mlton",
            "poc-sim-simulation-nation", "poc-sim-sonic-resonance", "poc-sim-screenfx"]
QUERY = """query($endCursor: String) { viewer { repositories(first: 50, after: $endCursor, ownerAffiliations: OWNER) {
  pageInfo { hasNextPage endCursor }
  nodes { name isFork isPrivate primaryLanguage { name }
    showcase: object(expression: "HEAD:.showcase") { ... on Tree { entries { name oid object { ... on Blob { byteSize text } } } } }
    readme: object(expression: "HEAD:README.md") { ... on Blob { text } }
    defaultBranchRef { target { ... on Commit { history(first: 30) { nodes { committedDate messageHeadline } } } } } } } } }"""
# commits that only dress a repo up don't count as work on the project
DRESSING = re.compile(r"screenshot to the README|README up to date|/readme-up-to-date|\.showcase|/showcase", re.I)

def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")

def read_repos():
    r = subprocess.run(["gh", "api", "graphql", "--paginate", "--jq", ".data.viewer.repositories.nodes[] | tojson", "-f", "query=" + QUERY], capture_output=True, text=True)
    if r.returncode: sys.exit("could not read the repos from GitHub: " + r.stderr)
    return [json.loads(line) for line in r.stdout.splitlines()]

def project(r, problems):
    """What a repo's project.toml says, or None if the repo has not opted in."""
    files = {e["name"]: e for e in (r["showcase"] or {}).get("entries", [])}
    if "project.toml" not in files: return None
    name = r["name"]
    try: t = tomllib.loads(files["project.toml"]["object"]["text"])
    except tomllib.TOMLDecodeError as e: problems.append(f"{name}: project.toml can't be read ({e})"); return None
    bad = [k for k in ("title", "group", "summary") if not isinstance(t.get(k), str) or not t[k].strip()]
    if not bad and t["group"] not in GROUPS: bad = [f"group (use one of {', '.join(GROUPS)})"]
    if bad: problems.append(f"{name}: project.toml needs " + ", ".join(bad)); return None
    for k in set(t) - {"title", "group", "summary", "watch", "demo", "question"}: problems.append(f"{name}: project.toml has an unknown line, {k}")
    ref = r["defaultBranchRef"]["target"]["history"]["nodes"]
    when = next((c["committedDate"] for c in ref if not DRESSING.search(c["messageHeadline"])), ref[-1]["committedDate"])
    return {**t, "name": name, "lang": (r["primaryLanguage"] or {}).get("name", ""), "when": when, "fork": r["isFork"], "private": r["isPrivate"], "files": files,
            "readme": (r.get("readme") or {}).get("text") or ""}

def fetch(p, file, dest, size, most):
    """Copy one picture out of a repo, unless we already have the same one. Returns a problem, or None."""
    from PIL import Image
    e = p["files"].get(file)
    if not e: return None
    old = dest.read_bytes() if dest.is_file() else None
    if old is None or hashlib.sha1(b"blob %d\0" % len(old) + old).hexdigest() != e["oid"]:
        old = subprocess.run(["gh", "api", f"repos/{USER}/{p['name']}/git/blobs/{e['oid']}", "-H", "Accept: application/vnd.github.raw"],
                             capture_output=True, check=True).stdout
    try: im = Image.open(io.BytesIO(old)); im.load()
    except Exception: return f"{p['name']}: {file} is not a picture"
    if im.size != size or len(old) > most: return f"{p['name']}: {file} must be {size[0]}x{size[1]} and at most {most // 1000} KB; it is {im.size[0]}x{im.size[1]}, {len(old) // 1000} KB"
    dest.write_bytes(old); p[file] = f"{dest.parent.name}/{dest.name}"

def small(p):
    """Make the small copy of a loop that the page shows, unless the one we have is of the same loop."""
    from PIL import Image, ImageSequence
    if "motion.webp" not in p: return
    full = OUT / p["motion.webp"]; dest = full.parent / "small" / full.name; mark = hashlib.sha1(full.read_bytes()).hexdigest().encode()
    if not (dest.is_file() and mark in dest.read_bytes()):
        im = Image.open(full); fs = [f.convert("RGB").resize(SMALL, Image.LANCZOS) for f in ImageSequence.Iterator(im)]
        # which loop it was made from is kept inside it, as a line of XMP
        fs[0].save(dest, save_all=True, append_images=fs[1:], duration=im.info.get("duration", 83), loop=0, quality=45, method=4, xmp=b"<!-- from " + mark + b" -->")
    p["small"] = f"motion/small/{full.name}"

def main():
    problems = []; projects = [p for p in (project(r, problems) for r in read_repos()) if p]
    if not projects: sys.exit("no repo has opted in, which can't be right: nothing was changed")
    for d in ("shots", "motion", "motion/small"): (OUT / d).mkdir(exist_ok=True)
    jobs = [(p, "thumbnail.jpg", OUT / "shots" / (p["name"] + ".jpg"), THUMB, THUMB_MAX) for p in projects]
    jobs += [(p, "motion.webp", OUT / "motion" / (p["name"] + ".webp"), MOTION, MOTION_MAX) for p in projects]
    with ThreadPoolExecutor(6) as x: problems += [e for e in x.map(lambda j: fetch(*j), jobs) if e]
    with ThreadPoolExecutor(4) as x: list(x.map(small, projects))
    used = {p.get(k) for p in projects for k in ("thumbnail.jpg", "motion.webp", "small")}
    for f in [*(OUT / "shots").iterdir(), *(OUT / "motion").rglob("*")]:
        if f.is_file() and f.relative_to(OUT).as_posix() not in used: f.unlink()

    def picture(p):  # a click opens it by itself, at full size
        return f'<a href="https://raw.githubusercontent.com/{USER}/{USER}/main/{p.get("motion.webp") or p["thumbnail.jpg"]}">{shown(p)}</a>'
    def shown(p):  # people who ask for less motion get the still picture
        still, moving, alt = p.get("thumbnail.jpg"), p.get("small"), esc(p["title"])
        img = f'<img src="{moving or still}" width="100%" alt="{alt}">'
        return f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{still}">{img}</picture>' if moving and still else img
    def rows(cells):
        out = ["<table>"]
        for i in range(0, len(cells), 3):
            out += ["<tr>"] + [f'<td width="33%" valign="top">{c}</td>' for c in cells[i:i + 3] + [""] * (3 - len(cells[i:i + 3]))] + ["</tr>"]
        return out + ["</table>", ""]
    by_name = {p["name"]: p for p in projects}; featured = []
    for n in FEATURED:
        p = by_name.get(n)
        if p and p.get("watch") and p.get("thumbnail.jpg"): featured.append(p)
        else: problems.append(f"{n}: featured, but it has not opted in or lacks a watch link or a thumbnail")
    url = lambda p: f"https://github.com/{USER}/{p['name']}"
    md = ['<picture><source media="(prefers-reduced-motion: reduce)" srcset="banner/shelf-still.jpg"><img src="banner/shelf.webp" width="100%" alt="'
          "Hi, I'm Dela. I build small worlds and let them run. A shelf of coloured doors slides open on a tiny town, a beach, a neon brick breaker, racing bikes and a goldfish."
          '"></picture>', "",
          "Simulations, games and creatures that learn to move, mostly made in Rust. "
          "Pick a picture to see it larger, or see the rest at **[weekendproject.app](https://weekendproject.app)**.", ""]
    md += rows([f'{picture(p)}<br><b>{esc(p["title"])}</b><br>{esc(p["summary"])}<br><sub>'
                f'<a href="{esc(p["watch"])}">Watch</a> · <a href="{url(p)}">Code</a></sub>' for p in featured])
    shut = sum(p["private"] for p in projects)
    private = f" {'The' if shut == len(projects) else f'{shut} of the'} repos are private, so their links work only for me." if shut else ""
    md += ["## The whole shelf", "", f"All {len(projects)} projects, newest first. Open a door.{private}", ""]
    for g, heading in GROUPS.items():
        v = sorted((p for p in projects if p["group"] == g), key=lambda p: p["when"], reverse=True)
        if not v: continue
        md += ["<details>", f"<summary><b>{heading}</b> ({len(v)})</summary>", "<br>", ""]
        facts = lambda p: " · ".join(x for x in (p["name"], p["lang"], p["when"][:7], "fork" if p["fork"] else "") if x)
        text = lambda p: f'<b><a href="{url(p)}">{esc(p["title"])}</a></b><br>{esc(p["summary"])}<br><sub>{facts(p)}</sub>'
        pics = [p for p in v if p.get("thumbnail.jpg")]
        if pics: md += rows([f'{picture(p)}<br>{text(p)}' for p in pics])
        md += [f"- {text(p)}" for p in v if not p.get("thumbnail.jpg")] + ["", "</details>", ""]
    md += ["<sub>People in these worlds move like real ones, thanks to the [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu) (created with funding from NSF EIA-0196217) and "
           "[100STYLE](https://www.ianxmason.com/100style/) by Ian Mason, Sebastian Starke and Taku Komura ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), changed).</sub>", ""]
    (OUT / "README.md").write_text("\n".join(md), encoding="utf-8")
    print(len(projects), "projects opted in,", sum("thumbnail.jpg" in p for p in projects), "with a picture,", sum("motion.webp" in p for p in projects), "that move")
    for p in projects:
        if "thumbnail.jpg" not in p["files"]: print("needs a picture:", p["name"])
    for p in projects:
        first = re.search(r'!\[[^\]]*\]\(([^)\s]+)|<img[^>]*?src="([^"]+)"', p["readme"])
        if "motion.webp" in p["files"] and (not first or (first[1] or first[2]) != ".showcase/motion.webp"):
            problems.append(f"{p['name']}: its README should open with .showcase/motion.webp")
    for e in problems: print("PROBLEM", e)
    return 1 if problems else 0

if __name__ == "__main__": sys.exit(main())
