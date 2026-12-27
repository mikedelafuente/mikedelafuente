# My GitHub profile page

`README.md` is what people see at <https://github.com/mikedelafuente>. **`scripts/build.py` writes it: never edit it by hand**, the next refresh would undo that.

## "Refresh my projects"

When I say this, or something like it, do all of it without asking:

1. Run `scripts/refresh.sh`. It clones repos that are new, updates the others, rebuilds the page and prints what changed. It never touches a repo with uncommitted work, and it publishes nothing.
2. Go through what it printed:
   - **Repos marked new, and "not on the page":** check that each is in the right place, by the rules below.
   - **"using the GitHub description":** for a new project, read its README and add one short, plain line to `SAY`. Say what it is, and claim nothing the README doesn't.
   - **"no picture":** for a new project, see "Pictures".
   - **"in SAY or FEATURED but not on the page":** the repo was renamed, deleted or hidden. Fix or remove its line.
3. Look at every new or changed picture in `shots/` before it goes out. **This repo is public, and most of the projects are private.** Nothing may show passwords, keys, real people's details, email addresses or an employer's material.
4. If you changed anything, run `python3 scripts/build.py ..` again, then read `git diff`.
5. Commit and push to `main`. Then open the live page and check that it shows the change (GitHub can take half a minute). If nothing changed, publish nothing and say so.
6. Tell me what was added, what was removed, and which new repos were left off and why.

## What goes on the page

| On the page | Repo names that start with |
| --- | --- |
| Simulations | `poc-sim-` |
| Machine learning | `poc-ml-` |
| Games | `poc-game-`, `brickbreak`, `template-bevy` |
| Apps | `app-`, `poc-app-` |
| Frameworks and engines | `poc-fmwk-` |

**Always left off:** websites and web projects (`poc-web-` and any site that is online), because listing them could invite attacks; dotfiles; docs and notes; utilities; skills; archives.

- What a project is counts for more than its name. If a new one has a name that puts it on the page but is a website or a web service, add it to `LEAVE_OUT` in `scripts/build.py`.
- A name that fits no group is left off. If it looks like a simulation, a game, an app or an engine, ask me which group it belongs in.
- Never write the name of a project that is left off in this repo: not in a file, a comment or a commit message. All of it is public, and so is its history. `LEAVE_OUT` is the one exception.

## Pictures

- A project's picture is the first image in its own README. To give it one, run the project, take a real screenshot, and add it near the top of that README, following that repo's own rules for changes. Never use a mock-up or a blank window.
- If it can't be run, or there is nothing to see yet, leave it without one. It is then listed under its group as a line of text.
- Building many Rust projects at once has run this computer out of memory. Build one at a time.

## The banner and the featured projects

A refresh leaves these alone. Change them only when I ask, though you may suggest a new project for them.

- `FEATURED` in `scripts/build.py` holds the nine: question, repo, name, public video, and moving picture if it has one. Every video has to be public.
- `scripts/motion.py` makes the files in `motion/` from videos on my computer. The top of the file says how to run it and where the typeface comes from. Keep the banner under 4 MB and each tile under 1 MB, and keep the still pictures: people who ask for less motion get those.
- Keep the motion capture credit at the bottom of the page. The license of 100STYLE requires it.
