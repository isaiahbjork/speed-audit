#!/bin/bash
# Speed audit: site/ holds the report page plus /before and /after.
# Publishes to the gh-pages branch of github.com/isaiahbjork/speed-audit as a normal commit (no force-push).
# GitHub Pages serves gh-pages; main holds the source and README and is never touched here.
set -e
REPO=isaiahbjork/speed-audit
ROOT=$(cd "$(dirname "$0")/.." && pwd)

OUT="$ROOT/site"
TMP=$(mktemp -d)
git clone -q --depth 1 --branch gh-pages "https://github.com/$REPO.git" "$TMP"
rsync -a --delete --exclude .git --exclude .DS_Store "$OUT/" "$TMP/"
touch "$TMP/.nojekyll"
cd "$TMP" && git add -A
if git diff --cached --quiet; then echo "gh-pages already up to date"; else git commit -qm "Publish site build" && git push -q origin gh-pages; fi
cd "$ROOT" && rm -rf "$TMP"
echo "https://isaiahbjork.github.io/${REPO#*/}/"
