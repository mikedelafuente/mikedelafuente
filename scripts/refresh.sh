#!/usr/bin/env bash
# Rebuild the page from what each repo says on GitHub, and show what changed. Publishes nothing.
# Repos don't have to be on this computer. One that has opted in but has no picture is cloned next to this repo.
set -euo pipefail
cd "$(dirname "$0")/.."; user=mikedelafuente
[ -z "$(git status --porcelain)" ] || { echo "This repo has uncommitted changes. Look at those first."; exit 1; }
git pull -q --ff-only
# this repo is public: commit with GitHub's no-reply address, never the personal one
git config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
bad=0; out=$(PYTHONDONTWRITEBYTECODE=1 python3 scripts/build.py) || bad=1
echo "$out"
for n in $(sed -n 's/^needs a picture: //p' <<<"$out"); do
  if [ -e "../$n" ]; then echo "already here: ../$n"
  elif git clone -q "git@github.com:$user/$n.git" "../$n"; then echo "cloned: ../$n"
  else echo "COULD NOT CLONE $n"; bad=1; fi
done
echo "== changes"; git add -AN; git status --short; git diff --stat -- README.md | tail -1
exit $bad
