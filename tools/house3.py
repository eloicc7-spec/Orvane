"""Project 02 v3 music engine: original arrangements (our own composition) performed with CC0 one-shot samples
(drums, percussion, vocal chops, chord stabs, FX — licence verified per sound page) + our synths (pads, bass, plucks, keys).
Samples are key-matched: chroma analysis → chord stabs/vocal chops transposed to the progression's chord tones.
Mix bus: sidechain, parallel drum compression, stereo pad widening, soft-clip limiter, loudness target set at mux.
python house3.py <style> <bars> <out.wav> [seed]  → wav + json (bpm, beat, bars, sections, accents)"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).parent))
import house as H  # noqa: E402
from house import SR, midi, lp, hp, place, reverb, delay, pad, pluck, epiano, piano, marimba, bass, riser, impact  # noqa: E402

SAMP = Path("/home/user/p02data/samples")
_cache = {}


def load(f):
    if f in _cache:
        return _cache[f]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    if len(x) == 0:
        return None
    nz = np.flatnonzero(np.abs(x) > 0.02 * np.abs(x).max())
    x = x[nz[0]:] if len(nz) else x
    x = x / (np.abs(x).max() + 1e-9)
    _cache[f] = x
    return x


def lowness(x):
    F = np.abs(np.fft.rfft(x[: SR // 3]))
    f = np.fft.rfftfreq(len(x[: SR // 3]), 1 / SR)
    return F[(f > 30) & (f < 120)].sum() / (F.sum() + 1e-9)


def pick(cat, rng, key=None, n=1):
    fs = sorted((SAMP / cat).glob("*.mp3"))
    xs = [(f, load(f)) for f in fs]
    xs = [(f, x) for f, x in xs if x is not None and len(x) > 200]
    if not xs:
        return []
    if key:
        xs.sort(key=lambda fx: -key(fx[1]))
        xs = xs[: max(2, len(xs) // 2)]
    idx = rng.permutation(len(xs))[:n]
    return [xs[i] for i in idx]


NOTES = np.array([0, 4, 7])


def chroma(x):
    seg = x[: SR]
    F = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    f = np.fft.rfftfreq(len(seg), 1 / SR)
    m = (f > 80) & (f < 2000)
    pc = np.round(12 * np.log2(f[m] / 440.0) + 69).astype(int) % 12
    c = np.bincount(pc, weights=F[m] ** 2, minlength=12)
    return c / (c.sum() + 1e-9)


def chord_of(x):
    """best (root, quality) among 24 triads"""
    c = chroma(x)
    best = (0, "min", -1)
    for r in range(12):
        for q, iv in (("maj", [0, 4, 7]), ("min", [0, 3, 7])):
            s = sum(c[(r + i) % 12] for i in iv)
            if s > best[2]:
                best = (r, q, s)
    return best


def shift(x, semis):
    if abs(semis) < 0.01:
        return x
    ratio = 2 ** (semis / 12)
    idx = np.arange(0, len(x) - 1, ratio)
    return np.interp(idx, np.arange(len(x)), x)


def fit(x, n):
    y = np.zeros(n)
    y[: min(n, len(x))] = x[:n]
    fade = min(n, int(0.01 * SR))
    y[n - fade:n] *= np.linspace(1, 0, fade)
    return y


STY = {
    #          bpm root  progression (chords as semitone offsets from root, quality)            elements
    "riviera": dict(bpm=122, root=57, prog=[(0, "min"), (-4, "maj"), (3, "maj"), (-2, "maj")], lead="pluck", bassk="rolling", perc=False, vox=True),
    "apres": dict(bpm=126, root=62, prog=[(0, "maj"), (-3, "min"), (-7, "maj"), (-5, "maj")], lead="piano", bassk="deep", perc=False, vox=True),
    "garage": dict(bpm=126, root=53, prog=[(0, "min"), (0, "min"), (-4, "maj"), (-2, "maj")], lead="pluck", bassk="rolling", perc=False, vox=False),
    "medsun": dict(bpm=120, root=55, prog=[(0, "min"), (-4, "maj"), (-2, "maj"), (-5, "min")], lead="marimba", bassk="deep", perc=True, vox=True),
    # v4 (28/12): dark deep house for the Dark Luxury line (low-passed pads, sparse piano, deep sub) and a bright dream style
    "noir": dict(bpm=116, root=50, prog=[(0, "min"), (-4, "maj"), (-9, "min"), (-2, "maj")], lead="piano", bassk="deep", perc=False, vox=True, dark=2600),
    "dream": dict(bpm=120, root=56, prog=[(0, "maj"), (-5, "maj"), (-3, "min"), (-7, "maj")], lead="pluck", bassk="deep", perc=True, vox=True),
}


def render(style, bars, seed=1, sections=None):
    rng = np.random.default_rng(seed)
    H.rng = np.random.default_rng(seed)
    S = STY[style]
    beat = 60 / S["bpm"]
    bar = 4 * beat
    N = int((bars * bar + 2.5) * SR)
    # sections: list of (name, n_bars); default: hook 2 · build 2 · drop 4 · ride rest
    sections = sections or [("hook", 2), ("build", 2), ("drop", 4), ("ride", bars - 8)]
    plan = []
    for name, nb in sections:
        plan += [name] * nb
    plan = plan[:bars]
    D, Mu, Lo, Fx, Vx = (np.zeros((N, 2)) for _ in range(5))
    K = pick("kick", rng, key=lowness)
    Cl = pick("clap", rng) or pick("snap", rng)
    Hh = pick("hat", rng)
    Oh = pick("ohat", rng)
    Sh = pick("shaker", rng)
    Pc = pick("perc", rng, n=2)
    Cr = pick("crash", rng)
    Vo = pick("vox", rng, n=3)
    Ws = pick("fx", rng, n=4)
    kick = K[0][1] if K else H.kick()
    clap = Cl[0][1] if Cl else H.clap()
    hat = Hh[0][1] if Hh else H.hat()
    ohat = Oh[0][1] if Oh else H.hat(True)
    shk = Sh[0][1] if Sh else H.shaker()
    accents = []
    root = S["root"]
    # vocal chop: estimate its pitch class and retune to the chord root each bar
    vox = []
    for f, x in Vo:
        r, q, _ = chord_of(x)
        vox.append((x[: int(beat * 2 * SR)], r))
    for b, sec in enumerate(plan):
        t0 = b * bar
        full = sec in ("drop", "ride", "peak")
        build = sec == "build"
        off, q = S["prog"][b % 4]
        chord = [off + i for i in ([0, 3, 7, 10] if q == "min" else [0, 4, 7, 11])]
        freqs = [midi(root + 12 + c) for c in chord]
        # ---- drums (samples)
        for k in range(4):
            tq = t0 + k * beat
            if full or (build and k % 2 == 0) or (sec == "hook" and style == "garage"):
                place(D, kick * (1.0 if k == 0 else 0.92), tq, 0.95)
            if full and k in (1, 3):
                place(D, clap, tq, 0.55, -0.08)
            if full or sec == "hook":
                place(D, ohat, tq + beat / 2, 0.32 if full else 0.18, 0.25)
            for s16 in range(4):
                if full or build or sec == "hook":
                    place(D, hat * (0.6 if s16 % 2 else 0.35), tq + s16 * beat / 4, 0.19, -0.3 if s16 % 2 else 0.3)
            if full:
                place(D, shk, tq + beat * 0.75, 0.25, 0.45)
        if build:  # clap roll in the last half of the build's last bar
            if b + 1 < len(plan) and plan[b + 1] != "build":
                for i in range(8):
                    place(D, clap * (0.3 + 0.08 * i), t0 + 2 * beat + i * beat / 4, 0.5, 0)
        if S["perc"] and full and Pc:
            for j, p in enumerate([0, 0.75, 1.5, 2.5, 3.0, 3.5]):
                x = Pc[j % len(Pc)][1]
                place(D, x[: int(0.4 * SR)], t0 + p * beat, 0.45, -0.5 if j % 2 else 0.5)
        # ---- harmony (synths, our own voicings)
        place(Mu, pad(freqs, bar + 0.2, 2400 if full else 1100), t0, 0.5 if full else 0.62)
        place(Mu, pad([f / 2 for f in freqs[:3]], bar + 0.2, 900), t0, 0.32)  # warm low-mid layer
        if S["lead"] == "piano":
            for p in ((0.5, 1.5, 2.5, 3.5) if full else (0, 2)):
                for f in freqs[:3]:
                    place(Mu, piano(f, beat * 0.9), t0 + p * beat, 0.42)
        elif S["lead"] == "marimba":
            seq = [0, 2, 3, 5, 6]
            for k in seq:
                n = root + 24 + chord[(k + b) % 3]
                place(Mu, marimba(midi(n), beat), t0 + k * beat / 2, 0.5, 0.25 if k % 2 else -0.25)
        if S["lead"] == "pluck" and (full or build or sec == "hook"):
            for k in range(8):
                n = root + 24 + chord[k % 3] + (12 if k in (3, 7) else 0)
                place(Mu, pluck(midi(n), beat * 0.5, 5000 if full else 1800), t0 + k * beat / 2, 0.38, 0.35 if k % 2 else -0.35)
        if style == "garage" and full:  # epiano stabs on the off-beats for energy
            for p in (0.5, 2.5):
                for f in freqs[:3]:
                    place(Mu, epiano(f * 2, beat * 0.4), t0 + p * beat, 0.25)
        # ---- bass
        bf = midi(root - 12 + off)
        if full:
            pos = [0.5, 1.5, 2.5, 3.5] if S["bassk"] == "deep" else [0.25, 0.5, 0.75, 1.25, 1.5, 1.75, 2.25, 2.5, 2.75, 3.25, 3.5, 3.75]
            for p in pos:
                place(Lo, bass(bf, beat * (0.45 if S["bassk"] == "deep" else 0.22), S["bassk"]), t0 + p * beat, 0.85)
        # ---- vocal chops (retuned to the chord root) on bars 1/3 of hook & drop
        if S["vox"] and vox and sec in ("hook", "drop", "peak") and b % 2 == 0:
            x, pc = vox[b % len(vox)]
            target = (root + off) % 12
            semis = ((target - pc + 6) % 12) - 6
            y = shift(x, semis)
            place(Vx, y, t0 + (0 if sec == "hook" else 0.5 * beat), 0.42, rng.uniform(-0.2, 0.2))
    # ---- FX at section changes
    idx = 0
    starts = {}
    for i, s in enumerate(plan):
        if i == 0 or plan[i - 1] != s:
            starts[i] = s
    for i, s in starts.items():
        t = i * bar
        if i > 0 and s in ("drop", "peak"):
            if Ws:
                place(Fx, Ws[0][1][: int(bar * SR)][::-1] * 0.6, max(0, t - min(bar, len(Ws[0][1]) / SR)), 0.5)  # reversed swell
            place(Fx, riser(bar), t - bar, 0.55)
            place(Fx, impact(), t, 0.65)
            if Cr:
                place(D, Cr[0][1], t, 0.35, 0.1)
            accents.append(round(t, 3))
        elif i > 0:
            if Ws:
                place(Fx, Ws[(idx + 1) % len(Ws)][1][: int(1.2 * SR)], t - 0.25, 0.35)
            accents.append(round(t, 3))
        idx += 1
    if Cr:
        place(D, Cr[0][1], 0, 0.25)
    # ---- sidechain + bus processing
    sc = np.ones(N)
    shape = 1 - 0.6 * np.exp(-np.arange(int(beat * SR)) / (0.085 * SR))
    for b, sec in enumerate(plan):
        if sec in ("drop", "ride", "peak", "build"):
            for k in range(4):
                i = int((b * bar + k * beat) * SR)
                seg = sc[i:i + len(shape)]
                seg[:] = np.minimum(seg, shape[: len(seg)])
    Mu = np.tanh(1.4 * Mu) / 1.2
    Mu = reverb(delay(Mu, S["bpm"], 0.75, 0.3, 0.22), 2.4, 0.28) * sc[:, None]
    side = Mu[:, 0] - Mu[:, 1]
    mid = (Mu[:, 0] + Mu[:, 1]) / 2
    Mu = np.stack([mid + side * 1.25, mid - side * 1.25], 1)  # widen pads
    if S.get("dark"):
        for c in range(2):
            Mu[:, c] = lp(Mu[:, c], S["dark"])
    Lo = Lo * sc[:, None]
    Lo = np.tanh(1.6 * Lo) / 1.3
    Lo[:, 0] = lp(Lo[:, 0], 380)
    Lo[:, 1] = lp(Lo[:, 1], 380)
    Vx = reverb(delay(Vx, S["bpm"], 0.5, 0.35, 0.3), 2.0, 0.3)
    Dp = np.tanh(3.0 * D) / 3.0  # parallel compression
    D = reverb(0.75 * D + 0.6 * Dp, 0.7, 0.06)
    Fx = reverb(Fx, 2.8, 0.35)
    mix = 0.8 * D + 1.15 * Mu + 0.5 * Lo + 0.75 * Vx + 0.6 * Fx
    for c in range(2):
        mix[:, c] = hp(mix[:, c], 30)
    total = bars * bar
    mix = mix[: int(total * SR)]
    mix = mix / (np.percentile(np.abs(mix), 99.7) + 1e-9) * 0.7
    mix = np.tanh(mix * 1.25) * 0.95
    meta = {"style": style, "bpm": S["bpm"], "beat": beat, "bar": bar, "bars": bars, "plan": plan, "accents": accents,
            "drop": accents[0] if accents else 0.0, "samples": [str(f.relative_to(SAMP)) for f, _ in (K + Cl + Hh + Oh + Sh + Pc + Cr + Vo + Ws)]}
    return mix, meta


if __name__ == "__main__":
    style, bars, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    secs = json.loads(sys.argv[5]) if len(sys.argv) > 5 else None
    mix, meta = render(style, bars, seed, secs)
    sf.write(out, mix, SR, subtype="PCM_24")
    json.dump(meta, open(out.rsplit(".", 1)[0] + ".json", "w"), indent=1)
    print(out, meta["bpm"], round(bars * meta["bar"], 2), "s", meta["accents"])
