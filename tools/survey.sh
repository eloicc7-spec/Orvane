#!/bin/bash
# Phase-2 footage survey on Mixkit (licence read per page; read-only)
cd "$(dirname "$0")"
OUT=/home/user/Vicecrypta-/projects/p02/v2/survey.jsonl
for q in ${QUERIES:-supercar}; do
  /home/user/Vicecrypta-/.venv/bin/python stock.py search "$q" 14 | sed "s/^/{\"q\":\"$q\",\"r\":/; s/$/}/" >> $OUT
done
echo DONE >> $OUT.done2
