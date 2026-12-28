"""Project 02 v4 cinematic motivation score (our own composition, 0 USD).
Original piano motif in D minor, low drone, ticking pulse, heartbeat kick, braam hits (detuned saw stack, filtered),
string-like pads, riser into the climax, final impact and a clean tail for the last word.
CC0 one-shots (kick, rim, crash, tom) from the verified sample pool; everything else synthesised here.
python score4.py <out.wav> [seed] [bpm]  → wav + json (bpm, beat, bar, sections, accents)"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).parent))
import house as H  # noqa: E402
import house3 as H3  # noqa: E402
from house import SR, midi, lp, hp, place, reverb, delay, pad, piano, bass, riser, impact, supersaw, env  # noqa: E402

# bars: tension 2 · struggle 3 · fall 1 · rise 2 · end 1  (9 bars ≈ 24 s at 90 BPM)
PLAN = [("tension", 2), ("struggle", 3), ("fall", 1), ("rise", 2), ("end", 1)]
MOTIF = [(0, 62, 1.0), (1, 65, 1.0), (2, 69, 1.5), (3.5, 67, 0.5)]   # beat, midi, length (D F A G) — original
MOTIF2 = [(0, 62, 0.5), (0.5, 65, 0.5), (1, 69, 1.0), (2, 72, 1.0), (3, 70, 1.0)]
PROG = [(0, "min"), (-4, "maj"), (-7, "min"), (-2, "maj")]          # Dm Bb Gm C


def braam(f, dur):
    n = int(dur * SR)
    x = supersaw(f, n, 7, 0.25) + 0.6 * supersaw(f / 2, n, 5, 0.2)
    x = lp(x, 900) * env(n, 0.02, dur * 0.6, 0.35, dur * 0.35)
    return np.tanh(2.2 * x) / 1.6


def render(seed=1, bpm=90):
    rng = np.random.default_rng(seed)
    H.rng = rng
    beat = 60 / bpm
    bar = 4 * beat
    plan = [n for n, k in PLAN for _ in range(k)]
    N = int((len(plan) * bar + 3.0) * SR)
    D, Mu, Lo, Fx = (np.zeros((N, 2)) for _ in range(4))
    K = H3.pick("kick", rng, key=H3.lowness)
    Rm = H3.pick("rim", rng) or H3.pick("snap", rng)
    Cr = H3.pick("crash", rng)
    Tm = H3.pick("tom", rng, n=2)
    kick = K[0][1] if K else H.kick()
    tick = Rm[0][1] if Rm else H.rim()
    root = 50
    accents, starts = [], {}
    for b, sec in enumerate(plan):
        t0 = b * bar
        if b == 0 or plan[b - 1] != sec:
            starts[sec] = round(t0, 3)
        off, q = PROG[b % 4]
        chord = [off + i for i in ([0, 3, 7] if q == "min" else [0, 4, 7])]
        fr = [midi(root + 12 + c) for c in chord]
        # drone + pads
        place(Mu, pad([f / 2 for f in fr], bar + 0.3, 600 if sec in ("tension", "fall") else 1500), t0, 0.55)
        if sec in ("struggle", "rise", "end"):
            place(Mu, pad(fr + [fr[0] * 2], bar + 0.3, 2600 if sec == "rise" else 1600), t0, 0.42)
        # ticking clock (dry, every beat) — tension and struggle
        if sec in ("tension", "struggle"):
            for k in range(4):
                place(D, tick[: int(0.12 * SR)] * (1.0 if k == 0 else 0.6), t0 + k * beat, 0.28, 0.35 if k % 2 else -0.35)
        # heartbeat kick (lub-dub) — struggle
        if sec == "struggle":
            for k in (0, 2):
                place(D, kick, t0 + k * beat, 0.8)
                place(D, kick * 0.6, t0 + k * beat + 0.22, 0.6)
        # piano motif
        mot = MOTIF if sec in ("tension", "struggle") else MOTIF2
        if sec != "fall":
            for p, n, ln in mot:
                tr = (off if sec in ("rise", "end") else 0)
                place(Mu, piano(midi(n + tr), beat * ln * 1.4), t0 + p * beat, 0.5 if sec != "rise" else 0.42)
                if sec == "rise":
                    place(Mu, piano(midi(n + tr + 12), beat * ln * 1.2), t0 + p * beat, 0.28)
        # fall: riser over the bar, silence on the last beat, then the climax hit
        if sec == "fall":
            place(Fx, riser(bar * 0.85), t0, 0.6)
        # rise: kick on 1 & 3, toms on 4, braam on 1, sub bass
        if sec == "rise":
            for k in range(4):
                if k in (0, 2):
                    place(D, kick, t0 + k * beat, 0.95)
                if k == 3 and Tm:
                    for j in range(3):
                        place(D, Tm[j % len(Tm)][1][: int(0.3 * SR)], t0 + k * beat + j * beat / 3, 0.6, -0.4 + 0.4 * j)
            place(Lo, braam(midi(root - 12 + off), bar * 0.9), t0, 0.7)
            for p in (0, 1.5, 2.5):
                place(Lo, bass(midi(root - 12 + off), beat * 0.9, "deep"), t0 + p * beat, 0.8)
        if sec in ("rise", "end") and (b == 0 or plan[b - 1] != sec):
            place(Fx, impact(), t0, 0.8)
            if Cr:
                place(D, Cr[0][1], t0, 0.4)
            accents.append(round(t0, 3))
        if sec == "end":
            place(Lo, braam(midi(root - 12), bar * 1.2), t0, 0.6)
    Mu = reverb(delay(Mu, bpm, 0.75, 0.3, 0.18), 3.2, 0.34)
    Lo = np.tanh(1.5 * Lo) / 1.3
    D = reverb(D, 1.2, 0.12)
    Fx = reverb(Fx, 3.0, 0.4)
    mix = 0.8 * D + 1.1 * Mu + 0.75 * Lo + 0.7 * Fx
    for c in range(2):
        mix[:, c] = hp(mix[:, c], 28)
    total = len(plan) * bar + 2.0
    mix = mix[: int(total * SR)]
    mix = mix / (np.percentile(np.abs(mix), 99.7) + 1e-9) * 0.72
    mix = np.tanh(mix * 1.2) * 0.95
    return mix, {"style": "score4", "bpm": bpm, "beat": beat, "bar": bar, "bars": len(plan), "plan": plan,
                 "sections": starts, "accents": accents, "duration": round(total, 3)}


if __name__ == "__main__":
    out = sys.argv[1]
    mix, meta = render(int(sys.argv[2]) if len(sys.argv) > 2 else 1, int(sys.argv[3]) if len(sys.argv) > 3 else 90)
    sf.write(out, mix, SR, subtype="PCM_24")
    json.dump(meta, open(out.rsplit(".", 1)[0] + ".json", "w"), indent=1)
    print(out, meta["bpm"], meta["duration"], "s", meta["sections"])
