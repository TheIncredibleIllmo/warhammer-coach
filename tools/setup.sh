#!/bin/sh
# Clone the four repos into this folder, or bring them up to date. Safe to repeat: it never throws work away.
set -eu
cd "$(dirname "$0")/.."
git config core.hooksPath .githooks
for pair in API:api UI:ui e2e:e2e extractor:extractor; do
  folder=${pair%%:*}
  [ -d "$folder/.git" ] || git clone -q "https://github.com/TheIncredibleIllmo/warhammer-coach-${pair##*:}.git" "$folder"
  git -C "$folder" config core.hooksPath ../.githooks
  if [ "$(git -C "$folder" branch --show-current)" = main ]; then git -C "$folder" pull -q --ff-only; fi
  echo "$folder: $(git -C "$folder" log -1 --format='%h %s')"
done
for app in UI e2e; do (cd "$app" && npm install --no-audit --no-fund --silent); done
