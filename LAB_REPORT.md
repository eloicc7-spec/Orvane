# Project 02 — Phase 1 audiovisual lab report (2026-12-27)
Six original pilot films, English, 1080×1920, 25-31 s. **Cost: 0 USD.** Nothing published, no accounts created, ViceCrypta
untouched (separate folder `projects/p02/`, separate branch `claude/p02-lab`).

## What each film is
| ID | Title | Structure / personality | Image source | Voice | Music (original) |
|---|---|---|---|---|---|
| A01 | Your dream life starts here | sensory, no voice; 4 quiet text cards; ends "Built one quiet morning at a time." | real footage (coast road, car, town, pool, yacht, port, sunset) | none | D major, nylon guitar + piano + strings |
| A02 | The perfect winter weekend | gentle first-person journey Friday→fire; "what the long weeks were for" | real footage (dashboard, Alps aerial, cable car, skiing, cabins, fire) | warm female (Kokoro af_heart) | F#m, celesta + choir + strings + flute |
| B01 | Imagine parking your car next to your living room | explainer: city → idea → how it works → "someone had to imagine it first" | real footage + **code-made illustration** (labelled) | narrator (am_michael) | E minor pulse, synth bass + arp + drums |
| B02 | Why Rolls-Royce puts stars inside its cars | craft explainer: leather → holes → fibres → hours → "worth doing slowly" | real footage + **code-made fibre-optic sky** (labelled, no brand footage) | narrator | C lydian, harp + music box + strings |
| C01 | He had everything except time | fictional short story, cold blue grade, ticking clock | real footage (watch, clock, rain, elderly couple) | older British male (bm_george) | A minor solo piano + cello + woodblock tick |
| C02 | Nobody saw the beginning | fictional rise: bus → second shift → workshop → open road | real footage (bus at dawn, mechanic, garage, motorcycle) | young male (am_adam) | D minor ostinato → F major lift, timpani |

**Facts (B series)** verified with official sources (`research/facts.md`): Porsche Newsroom (60-storey tower, patented car
lift that carries residents in their car to their unit); Rolls-Royce official pages/press (holes counted by hand, fibres set
and trimmed by hand, ≥9 h standard, >17 h personalised). The unverified "56th floor" was replaced by verified wording.
Honesty labels on screen: "ILLUSTRATION · not the actual building", "ILLUSTRATION · no brand footage", "FICTIONAL STORY".

## Brand signature (recognisable without the name)
Letterbox bars that slide away at the start + low piano note with air (sonic logo) · Golden/Blue-Hour grade with halation
and fine grain · Caladea serif titles + Inter Light chapter marker ("LUXURY EXPERIENCE · 01") · slow breathing push on
every shot · warm horizon line at the end · no shouting text, one line at a time.

## Tools (all free; licences in `licenses.tsv`)
Mixkit **Video Free License** clips only (commercial use, no attribution; each page checked, "Restricted" rejected
automatically) · FluidSynth + FluidR3 GM soundfont (MIT) for original scores composed by code · Kokoro-82M ONNX (Apache-2.0)
voices · FFmpeg (crop, zoompan push, xfade, grade, halation, grain) · numpy/Pillow illustrations · CC0 SFX + procedural
ambience (sea, wind, fire, rain, tick, city). Researched but not used now: Pexels (needs a free API key), Pixabay (needs
key), givemotion (excellent for typography/infographics — candidate for B-series explainers), AI image/video generation
(paid on APIMart → not authorised; offered below as an option).

## Production time and resources (4 CPU, no GPU)
Render per film 2.3-3.4 min (two in parallel); music 6 cues in ~1 min; voices ~2 min; footage search+download 45 clips
(~1.2 GB, 4K where available) ~25 min due to polite pacing; illustrations ~3 min. Total lab ≈ 3 h including tooling.
Per new film once tooling exists: ≈ 20-30 min (footage pick dominates), ~0 USD.

## Assessment (technical, by me — NOT audience data)
| Film | Visual | Emotion/narrative | Originality | Brand fit | Automation | Notes |
|---|---|---|---|---|---|---|
| A01 | 8 | 7 | 7 | 9 | 8 | most "brand" — calm, warm; could use one human moment |
| A02 | 8 | 8 | 7 | 8 | 8 | strongest mood; voice gaps let images breathe |
| B01 | 7 | 7 | 8 | 7 | 7 | illustration clear; lacks real footage of the tower (rights) |
| B02 | 7.5 | 8 | 8 | 8 | 7 | the fibre-sky illustration carries it |
| C01 | 8 | 8.5 | 8 | 8 | 8 | best story; cold grade differentiates C series |
| C02 | 8 | 8 | 7.5 | 9 | 8 | the most "on-brand" message: the beginning nobody sees |

## Limitations (honest)
- Stock footage is generic by nature; the same clips may appear on other channels. Real footage of specific places/brands
  (Porsche Design Tower, Rolls-Royce workshop) is not available free → illustrations, clearly labelled.
- No faces of a consistent protagonist in C-series (stock); stories rely on hands, objects, places and voice.
- Kokoro voices are good but less expressive than premium TTS; music from GM soundfont is clean but not "film score" level.
- Mixkit's newest (100xxx) clips don't expose direct downloads; Pexels/Pixabay need free API keys (owner action).

## Paid options (NOT used — for the owner to decide)
- AI stills via APIMart gpt-image-2 at 0.015 USD/image for hero shots/recreations (e.g. a stylised tower facade) — ~0.05-0.10 USD/film.
  Free alternative: code illustrations (as in B01/B02) or more stock.
- AI video (image-to-video) on APIMart: priced per second; would add realistic motion to recreations. Free alternative: depth parallax.

## Next steps (proposal)
1. Owner picks favourites / direction. 2. Free API keys for Pexels and Pixabay (owner creates accounts; keys saved as network
secrets) to widen footage choice. 3. Build a brief→film pipeline (script → footage search with licence check → music cue →
voice → render → QA) so each new film takes minutes. 4. Brand name + accounts only after the owner approves the look.
