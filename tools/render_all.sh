#!/bin/bash
# render the v2 pilots after downloads finish (FILMS="A01 ..." to choose)
cd /home/user/Vicecrypta-/projects/p02
while pgrep -f "dl.sh|get_ids.sh" >/dev/null; do sleep 15; done
for k in ${FILMS:-A01 A02 A03 A04 A05 A06}; do
  .venv/bin/python /home/user/p02wt/projects/p02/tools/edit2.py /home/user/p02wt/projects/p02/scripts/v2/$k.json 2>&1 | tail -2; echo "$k $SECONDS s"
done
echo ALLDONE
