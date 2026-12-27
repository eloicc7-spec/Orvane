# Project 02 · Lab phase 2 — new creative direction "luxury lifestyle" (27/12/2026)

**Status:** 6 new pilots (A01–A06), not published. Cost 0 USD. The 6 original v1 pilots were already delivered to the owner and are kept for comparison. A container reset deleted the local copies; they can be re-rendered from the v1 tools and specs in this branch.
**Name:** not decided. "Nexora" appears only as a placeholder on the identity boards.
**Separation:** own branch (`claude/p02-lab`), own files, licences and costs. Nothing touches ViceCrypta, which keeps
publishing on its own.

## 1. What changed compared with v1
| | v1 (6 pilots) | v2 (A01–A06) |
|---|---|---|
| Focus | facts + stories, narrated | aspiration: image + music, no narration |
| Framing | letterbox bars, explainer graphics | full-frame 9:16, no bars, no graphics |
| Hook | 0.6 s opening of bars retracting | frame 1 = the most striking shot + title (place/mood) |
| Music | General MIDI (FluidSynth) | original electronic house by code (melodic/après/garage/afro/deep/cinematic) |
| Editing | fixed cuts | cuts on the beat (exact grid), faster after the drop |
| Footage selection | manual | automatic by context (role), emotion (motion/light) and continuity (palette, scale, no repeats) |
| Camera | constant push | static/push/pull/drift, never two in a row; smart crop on saliency |
| Grade | one look | look per film + exposure matched shot by shot |
| Text | captions + labels | 1–3 serif lines (Cormorant/Bodoni), no slogans or speeches |

## 2. Pilots
| ID | Theme | Music (original) | Duration | Shots | Structure |
|---|---|---|---|---|---|
| A01 | Monaco lifestyle | melodic house 122 BPM | 15.7 s | 19 | hook 2 → build 4 → drop 8 (1 beat) → ride 4 → end |
| A02 | Après-ski | après/piano house 126 BPM | 21.9 s | 26 | hook → build → drop → party → ride → end |
| A03 | Dream garage | dark garage house 124 BPM | 19.4 s | 23 | static hook → build → drop 12 (1 beat) → road → end |
| A04 | Summer freedom | afro house 120 BPM | 24.0 s | 26 | hook → build → flow (2 beats) → peak (1 beat) → end |
| A05 | High-end living | deep house 118 BPM | 24.4 s | 16 | slow (4 beats) → detail (2 beats); no flashes |
| A06 | Earn your freedom | cinematic → drop 122 BPM | 20.7 s | 25 | effort (cold, desaturated, piano) → drop → freedom (warm) |
Each MP4 has an `*.edl.json` (clip, in-point, duration, move, exposure per shot): the basis for learning from retention later.

## 3. Licences checked (all commercial, 0 USD)
- **Footage:** Mixkit Video Free License, checked **page by page** before each download (`data-license="videoFree"`;
  "videoRestricted" rejected automatically). Logged in `licenses.tsv`. Commercial use and social media allowed, no attribution.
  Limits: no reselling the clips as such, and visible brands/people are not an endorsement. Cars with logos are used only as a backdrop.
- **Music and sound effects:** original, synthesised by code (`tools/house.py`). No samples or third-party audio. Ours.
- **Typefaces:** Cormorant Garamond, Bodoni Moda, Montserrat, Tenor Sans, Italiana and Cinzel. All SIL OFL 1.1 (text in `fonts/OFL_*.txt`);
  embedding them in video is allowed.
- **Voices:** none in v2. If needed: Kokoro (Apache-2.0, already in v1).
- **Honesty:** where the footage is not from the named place, the text says "STATE OF MIND" or a mood, not a location.
  Coordinates only appear with verified footage of the place.

## 4. Research: better music, voice, transitions and grade (free first)
- **Music:**
  - (a) Our synthesiser now; next step, more musical: arrangement variations, sidechain, vocal chops made from our own synthesis.
  - (b) Surge XT (GPL; the audio is ours) driven by DawDreamer. Free, much richer timbre. Recommended next step.
  - (c) Stable Audio Open: commercial use allowed under a revenue threshold, but it needs a Hugging Face account → **not now** (no accounts).
  - Rejected for commercial use: MusicGen (CC-BY-NC weights), free Suno/Udio plans (non-commercial).
  - Rejected for 3 platforms: YouTube Audio Library (YouTube only).
  - At publishing time: TikTok Commercial Music Library / Meta Sound Collection, free inside each app (not baked into the master).
- **Voice (only if a format needs it):**
  - Kokoro (Apache-2.0) is the best free option that is safe for commercial use.
  - XTTS-v2 and F5-TTS have non-commercial weights → rejected.
  - The most human option is still a real voice (the owner's or a hired one, not authorised).
- **Transitions:**
  - Hard cut on the beat (what pros use).
  - Flash only at the main drop; short punch-in at section changes.
  - Next: match-cuts by motion direction using the per-clip analysis.
- **Grade:**
  - FFmpeg chain per look (colour temperature, vibrance, S-curve, colour balance, fine grain, vignette) + exposure matching.
  - Next: our own 3D LUTs (.cube) generated from reference stills, free.

## 5. Automation (designed, partly built)
1. **Search:**
   - `stock.py` + `survey.sh` (Mixkit; licence read per page). 60+ themed searches, 120 clips verified.
   - Pexels/Pixabay have free APIs but need an account → pending owner decision.
2. **Shot selection:**
   - `edit2.py choose()`: roles per film; score = sharpness + light + motion fit + 4K/vertical resolution + continuity with the previous shot.
   - No repeats (it borrows from sibling roles before reusing).
3. **Beat sync:** `house.py` returns the exact grid; the editor cuts frame-exact with no drift.
4. **Learning:**
   - EDL per video + platform retention curves (when published) → which roles, durations and moves hold attention.
   - One variable per experiment, as in ViceCrypta.
5. **Time per film:** ~1–4 min of rendering on 4 CPUs (clip analysis is cached).

## 6. Self-review per pilot (frame contact sheets)
- **A01:** strong hook (red bodywork) + "MONACO / STATE OF MIND"; varied (sea, cars, champagne, people). Only 2–3 shots are really Monaco.
- **A02:** a coherent arc (slope → lifts → party → fire → sunset). Mountains are generic (not Courchevel). The text never names a resort.
- **A03:** the most "campaign" film (red, metal, night, motorbikes); the drop at 1 beat works. Several bike shots come from the same shoot.
- **A04:** the brightest and most aspirational (turquoise, sunsets, boats, party); the best candidate for the first test.
- **A05:** elegant but the weakest: Mixkit has no mansions or premium interiors. Built on watches, architecture, pools and glasses.
- **A06:** a cold → warm contrast with the drop on the switch; the effort section uses dawn running, gym, workshop and rain.

## 7. Limitations (honest)
- **Mixkit footage:**
  - There is little Monaco, Dubai, Courchevel or St. Moritz footage. A02 uses generic mountains; A01 has only 2–3 real Monaco shots.
  - For truly "premium" location footage you need paid banks or your own shoots (not authorised).
  - Some clips are 1080p (softer when cropped to 9:16). The selector prefers 4K/vertical.
- **Music:** synthesised music is clean and owned, but it does not yet match a professional producer. That is the main area to improve.
- **Competitors:** Instagram, TikTok and YouTube thumbnails are blocked by this environment's network, so their figures are reported, not verified.
