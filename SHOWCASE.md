# The `.showcase` folder

A repo is on [my profile page](https://github.com/mikedelafuente) only if it asks to be. It asks by having a `.showcase/project.toml` on its default branch. No file, no listing. To take a project off, delete the file.

These are the only rules for how a repo describes itself. Every repo follows them exactly, with the same names and the same sizes.

| File | Needed? | What it is |
| --- | --- | --- |
| `.showcase/project.toml` | Yes | Opts the repo in, and describes it |
| `.showcase/thumbnail.jpg` | Yes | A still picture, 800x500, at most 200 KB |
| `.showcase/motion.webp` | When something moves | A short, silent, looping picture, 560x350, at most 1 MB |

## `project.toml`

```toml
title = "Goldfish"
group = "simulation"
summary = "A fish, a glass bowl and a drop of ink, ray traced as it happens"
question = "How alive can a goldfish look when every ray of light is worked out?"
watch = "https://youtu.be/trR4HYz8BZU"
```

- **`title`** (needed): the project's name, as a person would say it.
- **`group`** (needed): `simulation`, `machine-learning`, `game`, `app` or `framework`. A new group is added to `GROUPS` in `scripts/build.py` first.
- **`summary`** (needed): one plain line, under about 80 characters, with no full stop. Say what it is. Claim nothing the project doesn't do yet.
- **`question`** and **`watch`** (optional, and only needed to be featured): the question the project set out to answer, and a public video of it.

## `thumbnail.jpg`

A real screenshot of the project running, at its most recognizable. Not a mock-up, a logo or an empty window.

## `motion.webp`

- For a game, a simulation, a creature that learns, or an app where movement is the point. An app that sits still doesn't need one.
- 3 to 6 seconds, about 12 frames a second. The loop has no visible jump.
- No captions, menus, debug panels or mouse pointer if they can be avoided.
- It needs a `thumbnail.jpg` beside it: people who ask for less motion see that instead.

## The repo's own README

The first picture in the README, just under the title, is the moving one if there is one:

```md
![What is happening in it, in words](.showcase/motion.webp)
```

Without a `motion.webp`, it is a still screenshot: a larger one if the repo has it, or else `.showcase/thumbnail.jpg`.

## What must not opt in

- Websites, web projects, and anything else that is online.
- Dotfiles, notes, docs, utilities, skills and archives.
- An employer's work.

**The page is public even when the repo is private**, and everything in `.showcase` is copied to it. Nothing in there may show passwords, keys, email addresses, real people's details or file paths with names in them.

## Making the files

`scripts/make_showcase.py` writes all three at the right sizes:

```sh
python3 scripts/make_showcase.py ../my-game --title "My Game" --group game \
    --summary "What it is, in one line" --picture shot.png \
    --video clip.mp4 --start 12
```

Then put the picture at the top of the README, and commit it all to the repo, by that repo's own rules for changes.
