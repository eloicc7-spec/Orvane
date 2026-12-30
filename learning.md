# Project 02 learnings
- RESULT: drawbox 't' is thickness, not time → animate bars/lines with overlay(eval=frame) or fade.
- RESULT: Mixkit rate-limits (429) → 2 s pacing + back-off; newest 100xxx clips have no direct mp4.
- RESULT: a soft dark gradient under captions is needed on bright footage (pool/sky).
- HYPOTHESIS (untested with audience): calm signature look + honest labels + 'the road, not the flex' message differentiates from generic luxury channels.

## Phase 2 (27/12) — preliminary, not yet measured on platforms
- Free Mixkit catalogue is strong for cars, sea/boats, ski, champagne/party, watches; weak for named luxury places (Monaco/Dubai/Courchevel), mansions and premium interiors (A05 is the weakest pilot for that reason).
- Selector must penalise same-shoot near-duplicates and blown/dark windows; otherwise the same rider/harbour repeats.
- White serif text over snow/sky needs a soft bottom gradient (no boxes).
- Competitors: place name in frame 1 + music-led edits are the recurring pattern among top performers (hypothesis).

## V4 (28/12) — from the owner's reference recordings (measured, not yet tested on our own accounts)
- PRELIMINARY EVIDENCE (reference measurements, 9 accounts): luxury edits cut on every beat (0.4-0.85 s shots at 110-136 BPM);
  dark-automotive edits do the opposite (3-5 s slow takes with ambient light); motivation uses either kinetic type (0.33 s) or a
  continuous minimal graphic story. Two rhythms, chosen per line, not one house style.
- PRELIMINARY EVIDENCE: frame 1 is always "the moment" (headlight on, jet over clouds, hand on a wheel, one giant word).
- PENDING HYPOTHESIS: a 3-beat sentence split across the hook (THEY SAW THE CAR. / NOT THE NIGHTS / THAT PAID FOR IT.) raises
  retention vs. no text — test P1 with/without text when accounts exist (one variable).
- PENDING HYPOTHESIS: POV first frames (hand on the helm, plane window) beat third-person openers for the Dream line.
- FACT (licences): Mixkit marks most moving-yacht, helicopter, private-jet and night-driving clips as Restricted; free stock alone
  cannot deliver "exclusive" — needs Pexels API (free key), licensed creators or own POV shoots.

## V5 (28/12) — measurements
- FACT (reference audio, owner's recordings, 48 kHz): platform playback ≈ -10.5 LUFS integrated, true peak ≈ 0 dBFS; energy
  is low-heavy (sub+bass 42-85 %, presence ≤4 %, air ≤1.2 %). Our masters now target -10.5 LUFS / -1 dBTP and that balance.
- FACT: V4 renders had non-square pixels (SAR 8456:8451) from even-rounding in the zoom/crop chain → edit4 forces setsar=1 and
  fails QA otherwise.
- PENDING HYPOTHESIS: kick-and-bass-led mixes (kick -12 dB RMS, bass -13/-14, music -17) read as "professional house" vs our
  V3/V4 pad-heavy mixes — validate by ear (owner) and later by retention.

## V7 (29/12)
- RESULT: tight 9:16 crops of 16:9 footage need a per-shot `x`; a 3-frame proof (`tools/proof7.py`) finds bad crops in seconds instead of a full render.
- RESULT: auto-exposure below 0.94 turns bright day/sunset shots grey; limit darkening to the noir look.
- RESULT: grain at CRF 17 gives ~50 Mbps files; cap at 20 Mbps with no visible loss.
- PENDING HYPOTHESIS: an own 3D piece (D) builds more brand recall than stock montages — measure once accounts exist.
- RESULT: check on-screen text against the app UI safe area (nothing essential below ~82 % of the height) on a cheap still BEFORE a long 3D render.
- RESULT (V8): check clip IDs against ALL earlier EDLs before rendering (`tools/check_v8.py`); reading titles missed two repeats.
- RESULT (V8): place text on a contact frame of the FINAL shot; three of five phrases first landed on the sun, a face or a lit deck.
- RESULT (V8): 3D render + montage in parallel saturate 4 cores (load 20+); run montages first, 3D at low priority.
- PENDING HYPOTHESIS (V8): shots with two depth layers feel less like stock than isolated objects.
- RESULT (V9): titles and keyframe strips hide weak moments; a dense time-labelled sheet per clip is needed to choose the in-point.
- RESULT (V9): one mid-shot frame per cut from the finished render exposes weak shots fast (8 replaced after the first draft).
- RESULT (V9): stock libraries lack modern mansions, private garages, night convoys and après-ski parties at this level; request them instead of filling.
- PENDING HYPOTHESIS (V9): one motionless phrase over fast photographs is rewatched more than changing texts.
- RESULT (V10): the title pattern missed editorial clips; the stock page field isEditorial is reliable (11 of the V9 clips are editorial).
- RESULT (V10): commercially usable stock has Lamborghini, some Ferrari, yachts and harbours, but almost no hypercars, collections at home or car + jet.
- RESULT (V10): thin type disappears over fast photographs; heavy condensed type holds.
- PENDING HYPOTHESIS (V10): effort and reward shots matched by shape (headlight/headlight, lamp/landing lights) are understood without text.
- RESULT (V11): ChatGPT A/B pairs asked for "same camera, change only the light" align to within a few pixels and can be animated for 0 USD with the car unchanged.
- RESULT (V11): text placed on the dark back of the subject stays readable and leaves the frame clean.
- PENDING HYPOTHESIS (V11): same pose, two lives (hard cut after black) will retain better than a montage of luxury clips.
- RESULT (V12): matched A/B images of ONE character carry a complete story for 0 USD when each shot has one light event and lasts under ~2.5 s.
- RESULT (V12): a frozen running pose only holds in 0.3-0.6 s cuts with moving background; real strides need generated video.
- PENDING HYPOTHESIS (V12): "everyone left / he did not" retains better than V11 "same man, other habits".
