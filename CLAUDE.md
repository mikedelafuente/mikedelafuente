# My GitHub profile page

`README.md` is what people see at <https://github.com/mikedelafuente>. **`scripts/build.py` writes it, and fills `shots/` and `motion/`: never edit those by hand.**

A repo is on the page only if it has opted in, with a `.showcase` folder of its own. **[SHOWCASE.md](SHOWCASE.md) has the rules for that folder**: names, sizes, and what must not opt in. Read it before you make or change one.

## "Refresh my projects"

When I say this, or something like it, do all of it without asking:

1. Run `scripts/refresh.sh`. It reads every repo's `.showcase` from GitHub, rebuilds the page and prints what changed. Repos don't have to be on this computer. It publishes nothing.
2. Deal with what it printed:
   - **"needs a picture":** the repo has opted in but has no `thumbnail.jpg`. The script has cloned it if it wasn't here. Pull it if it was, run `make demo`, take a real screenshot, make the files with `scripts/make_showcase.py` and, if something moves, the loop with `scripts/record_demo.py`, then put the picture at the top of its README. Merge them by that repo's own rules. Build one project at a time: many at once has run this computer out of memory. If it can't be run, leave it without a picture and tell me; it is listed as a line of text.
   - **"PROBLEM":** fix the file it names, in the repo it names.
3. If you merged anything, throw away the changes here (`git checkout . && git clean -fd shots motion`) and run `scripts/refresh.sh` again.
4. Look at every new or changed picture before it goes out. This repo is public, and most of the projects are private.
5. Commit and push to `main`. Then open the live page and check that it shows the change (GitHub can take half a minute). If nothing changed, publish nothing and say so.
6. Tell me what was added, changed and removed.

Never opt a repo in because it looks as if it belongs. You may suggest it; I decide.

## "Opt in <repo>"

Make its `.showcase` folder by the rules in SHOWCASE.md. If it has no `make demo`, give it one, by the same rules; a game that can't play itself yet gets a simple `--demo` mode. Merge it by that repo's own rules, then refresh.

## The banner and the featured projects

A refresh leaves these alone. Change them only when I ask.

- `FEATURED` in `scripts/build.py` lists the repos in the big tiles, in order. Each needs a `question` and a public `watch` link in its own `project.toml`.
- `scripts/banner.py` makes `banner/` from videos on my computer. The top of the file says how to run it. Keep it under 4 MB.
- Keep the motion capture credit at the bottom of the page. The license of 100STYLE requires it.

## This repo is public, and so is its history

Never write the name of a private repo that has not opted in: not in a file, a comment or a commit message.
