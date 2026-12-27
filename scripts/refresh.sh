#!/usr/bin/env bash
# Get the latest of every repo, rebuild the page, and say what changed. Publishes nothing.
#   scripts/refresh.sh [folder of clones]      (default: the folder this repo is in)
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); clones=${1:-$(dirname "$here")}; user=mikedelafuente
cd "$here"
[ -z "$(git status --porcelain)" ] || { echo "This repo has uncommitted changes. Look at those first."; exit 1; }
git pull -q --ff-only
# this repo is public: commit with GitHub's no-reply address, never the personal one
git config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
one() {
  d="$2/$1"
  if [ ! -e "$d" ]; then
    if git clone -q "git@github.com:$3/$1.git" "$d" 2>/dev/null; then echo "new: $1"; else echo "COULD NOT CLONE $1"; fi
  elif [ -n "$(git -C "$d" status --porcelain 2>/dev/null)" ]; then echo "left alone, has uncommitted work: $1"
  else timeout 60 git -C "$d" pull -q --ff-only >/dev/null 2>&1 || echo "left alone, could not fast-forward: $1"; fi
}
export -f one
gh repo list "$user" --limit 1000 --json name,isEmpty --jq '.[] | select(.isEmpty | not) | .name' | grep -vx "$user" |
  xargs -P 6 -I{} bash -c 'one "$@"' _ {} "$clones" "$user"
echo "== page"; python3 scripts/build.py "$clones"
missing=0; for f in $(grep -oE '(motion|shots)/[A-Za-z0-9._-]+\.(webp|jpg)' README.md | sort -u); do [ -f "$f" ] || { echo "MISSING $f"; missing=1; }; done
echo "== changes"; git add -AN; git status --short; git diff --stat -- README.md | tail -1
exit $missing
