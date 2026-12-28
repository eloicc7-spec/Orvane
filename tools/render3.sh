#!/bin/bash
cd /home/user/p02data
for k in ${FILMS:-V3_01 V3_02 V3_03 V3_04}; do
  .venv/bin/python /home/user/p02/projects/p02/tools/edit3.py /home/user/p02/projects/p02/scripts/v3/$k.json 2>&1 | tail -2; echo "$k $SECONDS s"
done
echo ALLDONE
