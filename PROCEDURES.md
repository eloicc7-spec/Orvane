# ORVANE · Procedures
1. **Research → shortlist:**
   - search (Pixabay / Storyblocks MCP);
   - contact sheets;
   - visual selection (no generic, touristy or ordinary shots).
2. **Licence check:** every clip in `licenses.tsv` (source page, licence, author). Storyblocks: only after a subscription and the owner's request.
3. **Edit:**
   - hand EDL (`scripts/<batch>/<id>.json`) → `python tools/edit4.py <spec>`;
   - QA: 1080×1920, SAR 1:1, no repeated clip, ≤2 hand shots, frame 1 = moment.
4. **Owner review:** private MP4 sent to the owner; nothing is published.
5. **Publishing (when approved):**
   - a 0-music master + the song added in-app (TikTok/IG/YT), or CML via API;
   - publishing procedure to be written once accounts exist.
6. **Learning:** `tools/learn.py ingest <edl>` → metrics → report (one variable per experiment).
