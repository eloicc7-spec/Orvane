# Project 02 · Lab V3 (28/12/2026) — 4 pilots, 0 USD, nothing published

**Brief:**
- Emotional base: A04 (summer). Theme: A01 (Monaco). Editing rhythm: A03 (garage). A02 (après-ski) stays as a content line.
- Luxury lifestyle brand, not motivation and not generic compilations.

## 1. Pilots
| ID | Theme | Music (original, CC0 samples + our synths) | Duration | Hook (frame 1) | Ending |
|---|---|---|---|---|---|
| V3_01 | Monaco Lifestyle | riviera melodic house 122 BPM | 19.7 s | red bodywork/headlight in close-up | loop to the hook |
| V3_02 | Après-Ski Experience | après piano house 126 BPM | 21.0 s | snowboarder on a sunny slope | loop |
| V3_03 | Dream Garage | energetic garage house 126 BPM | 17.1 s | motorcyclist riding at camera, headlight on | loop |
| V3_04 | Mediterranean Summer | afro/deep house 120 BPM | 24.0 s | sailboat on open sea | loop |
- No narration and no text.
- No location names: Mixkit footage does not let us prove "Monaco" in every shot, so no false places are attributed.
- Each hook is unique and excluded from the other pilots.

## 2. What improved compared with V2 (implemented, free)
- **Semantic selection (CLIP, MIT, local on CPU):**
  - Each shot is described in words ("champagne poured into a crystal flute, golden bokeh").
  - The engine scores every 0.5 s of every clip and picks the matching moment, sharp and well exposed.
  - It penalises blown/dark frames and shots from the same shoot.
- **Music v3:**
  - Our own arrangements (hook → build with clap roll → drop with impact/crash → ride).
  - Real drums and percussion from **CC0 samples**; vocal chops tuned to the chord root (chroma analysis).
  - Sidechain, parallel compression, wide pads, warm layer in the low mids.
- **Cuts aligned with the music:** each section has its own rhythm (2 beats in hook/build, 1 beat in the drop, 4 in the outro). The drop always lands on a cut.
- **Cinematic grade:**
  - Our own 3D LUTs (.cube) per film: filmic curve, split toning, highlight roll-off.
  - Plus exposure matching, soft bloom in RGB, fine grain and vignette.
- **Natural ending:**
  - The last shot is the hook clip ending exactly where the film starts, so a replay feels seamless.
  - Without a clean window, it falls back to a normal shot.
- **Footage:** 31 new clips (sailing, turquoise sea, aerial coastlines, pool party, restaurant/chef, bar), 200 in total, 4K/vertical prioritised.

## 3. Licences (all commercial, logged in licenses.tsv)
- **Video:** Mixkit Video Free License, read page by page; "Restricted" rejected automatically.
- **Audio samples:** Freesound **CC0 1.0** only, licence checked on each sound page before downloading (public HQ previews, 128 kbps).
- **Synthesis, arrangements and mix:** ours.
- **Typefaces:** OFL.
- **CLIP model:** MIT (OpenAI weights, Xenova ONNX port).
- **Platform music:**
  - The TikTok CML can be added through the Content Posting API (approved app + `discovery.cml.read` scope).
  - Meta Sound Collection: only inside FB/IG.
  - YouTube Audio Library: licence varies by track → not baked into the master.

## 4. Learning system (independent of ViceCrypta)
- `tools/learn.py`: ingest EDL → `analytics/videos.json`.
- Platform metrics with a retention curve → hold per shot by semantic category, move, length, section and music.
- Evidence classes: pending → preliminary (≥3) → consolidated (≥8).
- `weights.json` for the editor once there is data. Nothing shared with ViceCrypta.

## 5. Identity (3 directions, no name decided)
- ORVANE (Riviera Noir), HAUTVAL (Quiet Altitude), Azurelle (Golden Mediterranean). Each has:
  - a code-drawn mark;
  - a wordmark in an OFL typeface;
  - a palette;
  - bios for IG, TikTok and YT;
  - a 1.2 s **audiovisual signature** (end tag + its own sonic logo).
- @nexora already exists on TikTok (16.8 K followers) and so do its variants → risky as a name.
- Trademarks and Instagram are not checked.

## 6. Honest limitations
- **Footage:**
  - Mixkit has no truly exclusive footage (real Monaco, Courchevel, superyachts with people, private villas).
  - The jump in "exclusivity" needs our own shoots, licensed creators or paid banks (not authorised). Free next step: a Pexels/Pixabay API key (owner account).
- **Music:**
  - Much better than V2 (real drums, vocals, arrangement), but samples come from 128 kbps previews and the synths are still basic.
  - It does not yet match a top professional production. Free next step: Surge XT (GPL) + DawDreamer.
- **Competitors:**
  - Shot durations and Shorts music are not visible without downloading their videos (not done, by your instruction).
  - Per-video TikTok stats need a login.
