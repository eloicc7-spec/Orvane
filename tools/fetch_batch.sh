#!/bin/bash
# download selection (id → slug from candidates); polite pacing is inside stock.py
cd "$(dirname "$0")/.."
while read name id; do
  [ -f footage/$name.mp4 ] && continue
  slug=$(grep -o "[a-z0-9-]*-$id\$" research/candidates.txt | head -1)
  [ -z "$slug" ] && slug=$(grep -h -o "[a-z0-9-]*-$id" research/*.txt | head -1)
  [ -z "$slug" ] && { echo "noslug $name $id"; continue; }
  ../../.venv/bin/python tools/stock.py get "https://mixkit.co/free-stock-video/$slug/" "$name" > /dev/null 2>logs/fetch_$name.err && echo "ok $name" || echo "FAIL $name $(tail -1 logs/fetch_$name.err)"
done < research/selection.txt
