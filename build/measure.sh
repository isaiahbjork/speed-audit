#!/bin/bash
# RUNS (default 5) Lighthouse runs per version x form factor against the live GitHub Pages URLs, interleaved so
# machine load hits both versions alike. Usage: measure.sh <lighthouse-bin-dir>
set -u
LH="$1/lighthouse"; OUT="$HOME/upwork-portfolio/speed-audit/lighthouse"; BASE="https://isaiahbjork.github.io/speed-audit"
for i in $(seq 1 ${RUNS:-5}); do for ff in mobile desktop; do for v in ${VERSIONS:-before after}; do
  extra=""; [ $ff = desktop ] && extra="--preset=desktop"
  "$LH" "$BASE/$v/" $extra --quiet --chrome-flags="--headless=new" --output=json --output=html --output-path="$OUT/$v-$ff-$i" >/dev/null 2>&1
  echo "$v $ff $i done"
done; done; done
