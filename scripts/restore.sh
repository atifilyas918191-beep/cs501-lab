#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
in="snapshots/${1:-baseline}"
test -f "$in/lab.db"
docker compose down
docker load -i "$in/app.tar"
cp "$in/lab.db" data/lab.db
docker compose up -d --no-build
echo "Restored from $in"
