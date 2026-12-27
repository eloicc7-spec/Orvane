#!/bin/bash
# download Mixkit clips by id (licence re-verified on the page by stock.py get)
cd "$(dirname "$0")"
S=/home/user/Vicecrypta-/projects/p02/v2/survey.jsonl
for id in "$@"; do
  f=/home/user/Vicecrypta-/projects/p02/footage/v2_$id.mp4
  [ -s "$f" ] && continue
  page=$(grep -o "https://mixkit.co/free-stock-video/[a-z0-9-]*-$id/" $S | head -1)
  [ -z "$page" ] && { echo "nopage $id"; continue; }
  /home/user/Vicecrypta-/projects/p02/.venv/bin/python stock.py get "$page" v2_$id 2>&1 | tail -1 | cut -c1-120
done
