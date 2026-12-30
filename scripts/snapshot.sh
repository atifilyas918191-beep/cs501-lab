#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out="snapshots/${1:-baseline}"
mkdir -p "$out"
docker compose stop
cp data/lab.db "$out/lab.db"
docker save cs501-app:lab -o "$out/app.tar"
git rev-parse HEAD > "$out/commit.txt"
docker compose start
echo "Snapshot saved to $out"
