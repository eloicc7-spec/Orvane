#!/bin/bash
cd "$(dirname "$0")/.."
while read name id; do
  [ -f footage/$name.mp4 ] && continue
  slug=$(grep -h -o "[a-z0-9-]*-$id\b" research/*.txt | head -1)
  ../../.venv/bin/python tools/stock.py get "https://mixkit.co/free-stock-video/$slug/" "$name" > /dev/null 2>logs/fetch_$name.err && echo "ok $name" || echo "FAIL $name $(tail -1 logs/fetch_$name.err)"
done < research/selection3.txt
echo done
