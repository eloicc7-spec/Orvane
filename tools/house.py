"""Project 02 phase 2 — original electronic music by code (numpy/scipy synthesis, no samples, no third-party audio).
Styles: melodic, apres, deep, afro, garage, cinematic→drop. Exact BPM grid is returned so the editor cuts on beats.
python house.py <style> <seconds> <out.wav> [seed] [drop_at_s]   → writes wav + <out>.json (bpm, beats, bars, drop)."""
import json
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(7)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lp(x, f, o=2):
    return sosfilt(butter(o, min(f, SR / 2 - 100) / (SR / 2), "low", output="sos"), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f / (SR / 2), "high", output="sos"), x)


def bp(x, f1, f2):
    return sosfilt(butter(2, [f1 / (SR / 2), f2 / (SR / 2)], "band", output="sos"), x)


def env(n, a, d, s=0.0, r=0.0, hold=None):
    a, d, r = int(a * SR) + 1, int(d * SR) + 1, int(r * SR) + 1
    hold = n if hold is None else int(hold * SR)
    e = np.full(n, s, float)
    e[:a] = np.linspace(0, 1, a)[:n]
    if a < n:
        k = min(d, n - a)
        e[a:a + k] = 1 + (s - 1) * (1 - np.exp(-5 * np.arange(k) / d))
    if hold < n:
        e[hold:] = e[min(hold, n - 1)] * np.exp(-5 * np.arange(n - hold) / r)
    return e


def saw(f, n, ph=0.0):
    t = np.arange(n) / SR
    return 2 * ((f * t + ph) % 1.0) - 1


def supersaw(f, n, voices=7, det=0.18):
    out = np.zeros(n)
    for i in range(voices):
        out += saw(f * 2 ** (det * (i - voices // 2) / voices / 12 * 1.0), n, rng.random())
    return out / voices


# ---------- instruments ----------
def kick(punch=1.0):
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 32) * punch
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    click = hp(rng.standard_normal(n), 3000) * np.exp(-t * 400) * 0.25
    return np.tanh(1.6 * (body + click))


def clap():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    nz = bp(rng.standard_normal(n), 900, 5500)
    e = np.zeros(n)
    for o in (0, 0.009, 0.018):
        k = int(o * SR)
        e[k:] += np.exp(-(t[: n - k]) * 60)
    e += 0.6 * np.exp(-t * 14)
    return nz * e * 0.6


def hat(open_=False):
    n = int((0.28 if open_ else 0.06) * SR)
    t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7500, 4) * np.exp(-t * (14 if open_ else 90)) * (0.35 if open_ else 0.3)


def shaker():
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 4000, 11000) * np.sin(np.pi * t / t[-1]) ** 2 * 0.15


def conga(pitch=1.0):
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    f = 200 * pitch * (1 + 0.5 * np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) * 0.45


def rim():
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1700 * t) + bp(rng.standard_normal(n), 2000, 6000)) * np.exp(-t * 120) * 0.25


def pluck(f, dur, bright=4000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = 0.6 * saw(f, n) + 0.4 * np.sign(np.sin(2 * np.pi * f * t))
    cut = 300 + bright * np.exp(-t * 18)
    # time-varying lowpass approximated in blocks
    out = np.zeros(n)
    B = 512
    for i in range(0, n, B):
        out[i:i + B] = lp(x[i:i + B + 64], cut[i], 1)[: len(out[i:i + B])]
    return out * np.exp(-t * 6) * 0.5


def epiano(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    mod = np.sin(2 * np.pi * f * 14 * t) * 1.8 * np.exp(-t * 9)
    car = np.sin(2 * np.pi * f * t + mod) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
    return car * np.exp(-t * 1.6) * trem * 0.35


def piano(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (1.2 + k * 0.9)) / k ** 1.3 for k in range(1, 9))
    return x * (1 - np.exp(-t * 400)) * 0.5


def marimba(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 20)) * np.exp(-t * 7) * 0.45


def pad(freqs, dur, cutoff=2200):
    n = int(dur * SR)
    x = sum(supersaw(f, n) for f in freqs) / len(freqs)
    x = lp(x, cutoff, 2)
    return x * env(n, 0.25, 0.4, 0.85, 0.5, hold=max(0, dur - 0.3)) * 0.6


def bass(f, dur, kind="deep"):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * f * t)
    if kind == "deep":
        x = sub + 0.35 * (lp(saw(f, n), 1500, 2) * np.exp(-t * 12) + lp(saw(f, n), 500, 2))
    else:  # rolling / reese
        x = sub + 0.3 * lp(saw(f, n) + saw(f * 1.006, n), 900, 2)
    return np.tanh(1.4 * x) * env(n, 0.004, 0.1, 0.8, 0.05, hold=max(0, dur - 0.04)) * 0.55


def riser(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    out = np.zeros(n)
    B = 1024
    for i in range(0, n, B):
        out[i:i + B] = bp(nz[i:i + B + 256], 300 + 7000 * (i / n) ** 2, 400 + 9000 * (i / n) ** 2)[: len(out[i:i + B])]
    return out * (t / t[-1]) ** 2 * 0.35


def impact():
    n = int(2.5 * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-t * 8)) / SR) * np.exp(-t * 2.2)
    return np.tanh(2 * boom + 0.3 * lp(rng.standard_normal(n), 1500) * np.exp(-t * 3)) * 0.7


def reverb(x, secs=2.4, wet=0.25, pre=0.02):
    n = int(secs * SR)
    t = np.arange(n) / SR
    irs = []
    for _ in range(2):
        ir = rng.standard_normal(n) * np.exp(-t * 6.9 / secs)
        ir = lp(ir, 6000)
        ir[: int(pre * SR)] = 0
        irs.append(ir / np.sqrt((ir ** 2).sum()))
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    y = np.stack([fftconvolve(x[:, i], irs[i])[: len(x)] for i in range(2)], 1)
    return x * (1 - wet) + y * wet * 1.6


def delay(x, bpm, frac=0.75, fb=0.35, wet=0.3):
    d = int(60 / bpm * frac * SR)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    y = x.copy()
    tap = x.copy()
    for k in range(1, 6):
        tap = np.roll(tap, d, 0) * fb
        tap[:d] = 0
        ch = k % 2
        y[:, ch] += tap[:, ch] * wet * 2
    return y


# ---------- styles ----------
STYLES = {
    # bpm, root midi, progression (scale degrees as chords in semitones from root), flavour
    "melodic": dict(bpm=122, root=57, prog=[[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]], lead="pluck", bass="rolling", perc="house"),
    "apres": dict(bpm=126, root=60, prog=[[0, 4, 7], [-3, 0, 4], [-7, -3, 0], [-5, -1, 2]], lead="piano", bass="deep", perc="house"),
    "deep": dict(bpm=118, root=53, prog=[[0, 3, 7, 10], [5, 8, 12, 15], [-2, 2, 5, 9], [3, 7, 10, 14]], lead="epiano", bass="deep", perc="deep"),
    "afro": dict(bpm=120, root=55, prog=[[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]], lead="marimba", bass="deep", perc="afro"),
    "garage": dict(bpm=124, root=50, prog=[[0, 3, 7], [0, 3, 7], [-4, 0, 3], [-2, 1, 5]], lead="pluck", bass="rolling", perc="house"),
    "cinematic": dict(bpm=122, root=57, prog=[[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]], lead="pluck", bass="rolling", perc="house"),
}


def place(buf, snd, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    s = snd[: len(buf) - i]
    if s.ndim == 1:
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        buf[i:i + len(s), 0] += s * gain * l * 1.41
        buf[i:i + len(s), 1] += s * gain * r * 1.41
    else:
        buf[i:i + len(s)] += s * gain


def render(style, secs, seed=1, drop_at=None, open_bars=0):
    global rng
    rng = np.random.default_rng(seed)
    S = STYLES[style]
    bpm = S["bpm"]
    beat = 60 / bpm
    bar = 4 * beat
    nbars = int(np.ceil(secs / bar)) + 1
    N = int((nbars * bar + 3) * SR)
    drums, music, low, fx = (np.zeros((N, 2)) for _ in range(4))
    K, C, H, HO, SH = kick(), clap(), hat(), hat(True), shaker()
    drop_bar = 0 if drop_at is None else int(round(drop_at / bar))
    melody_seq = rng.permutation([0, 7, 12, 3, 10, 7, 15, 12])
    for b in range(nbars):
        t0 = b * bar
        full = b >= drop_bar
        chord = S["prog"][b % 4]
        # --- drums
        for q in range(4):
            tq = t0 + q * beat
            if full or style == "cinematic" and b >= drop_bar - 1 and q % 2 == 0:
                place(drums, K, tq, 1.0)
            if full:
                place(drums, HO if S["perc"] != "deep" else H, tq + beat / 2, 0.8, 0.2)
                if q in (1, 3):
                    place(drums, C, tq, 0.9 if S["perc"] != "deep" else 0.6, -0.1)
            for s16 in range(4):
                if full or (style != "cinematic"):
                    place(drums, SH, tq + s16 * beat / 4, 0.7 if s16 % 2 else 0.4, 0.4)
        if full and S["perc"] == "afro":
            pat = [0, 0.75, 1.5, 2.5, 3, 3.5]
            for j, p in enumerate(pat):
                place(drums, conga(1.0 if j % 2 else 1.5), t0 + p * beat, 0.8, -0.5 if j % 2 else 0.5)
            for p in (0.5, 1.75, 2.25, 3.75):
                place(drums, rim(), t0 + p * beat, 0.7, 0.3)
        # --- harmony
        root = S["root"]
        freqs = [midi(root + 12 + c) for c in chord]
        if style in ("melodic", "garage", "cinematic", "afro"):
            place(music, pad(freqs, bar + 0.2, 1800 if full else 900), t0, 0.55 if full else 0.7)
        if S["lead"] == "epiano":
            for p in (0, 1.5, 2.5) if full else (0,):
                for f in freqs:
                    place(music, epiano(f, beat * 1.4), t0 + p * beat, 0.5, rng.uniform(-0.3, 0.3))
        if S["lead"] == "piano":
            for p in (0.5, 1.5, 2.5, 3.5) if full else (0, 2):
                for f in freqs:
                    place(music, piano(f, beat * 0.9), t0 + p * beat, 0.45)
        # --- melody / arp
        steps = 8 if style != "deep" else 4
        for k in range(steps):
            n = root + 24 + chord[k % len(chord)] + (12 if k in (3, 7) else 0)
            if S["lead"] == "pluck" and (full or style == "cinematic"):
                place(music, pluck(midi(n), beat * 0.5, 4500 if full else 1500), t0 + k * beat / 2, 0.42, 0.35 if k % 2 else -0.35)
            if S["lead"] == "marimba" and k in (0, 2, 3, 5, 6):
                place(music, marimba(midi(root + 24 + melody_seq[(b * 3 + k) % 8] % 12 + chord[0]), beat), t0 + k * beat / 2, 0.55, 0.2)
        if style == "cinematic" and not full:
            place(music, piano(midi(root + chord[0]), bar * 1.2), t0, 0.7)
            place(music, piano(midi(root + 12 + chord[1]), bar), t0 + 2 * beat, 0.4)
        # --- bass (offbeat house bass)
        bf = midi(root - 12 + chord[0])
        if full:
            pos = [0.5, 1.5, 2.5, 3.5] if S["bass"] == "deep" else [0.25, 0.5, 0.75, 1.25, 1.5, 1.75, 2.25, 2.5, 2.75, 3.25, 3.5, 3.75]
            for p in pos:
                place(low, bass(bf, beat * (0.45 if S["bass"] == "deep" else 0.22), S["bass"]), t0 + p * beat, 0.9)
        elif style == "cinematic":
            place(low, bass(bf, bar, "deep") * 0.6, t0, 0.6)
    # --- FX around the drop
    if drop_bar > 0:
        r = riser(bar)
        place(fx, r, drop_bar * bar - bar, 0.8)
        place(fx, impact(), drop_bar * bar, 0.9)
    place(fx, impact(), 0, 0.5)
    # --- sidechain (duck music/bass on every kick from drop)
    sc = np.ones(N)
    shape = 1 - 0.65 * np.exp(-np.arange(int(beat * SR)) / (0.09 * SR))
    for b in range(drop_bar, nbars):
        for q in range(4):
            i = int((b * bar + q * beat) * SR)
            seg = sc[i:i + len(shape)]
            seg[:] = np.minimum(seg, shape[: len(seg)])
    music = np.tanh(1.5 * music) / 1.2
    music = reverb(delay(music, bpm, 0.75, 0.35, 0.25), 2.6, 0.3) * sc[:, None]
    low = low * sc[:, None]
    drums = reverb(drums, 0.8, 0.08)
    fx = reverb(fx, 3.0, 0.35)
    # filter-opening build over the first `open_bars` (hook from frame 1, energy rises without delaying it)
    ob = int(open_bars * bar * SR)
    if ob > 0:
        Bk = 2048
        for i in range(0, min(ob, N), Bk):
            fc = 500 * (9000 / 500) ** ((i / ob) ** 1.5)
            for ch in range(2):
                seg = music[i:i + Bk, ch]
                music[i:i + Bk, ch] = lp(seg, fc, 1)
    mix = 0.6 * drums + 1.7 * music + 0.36 * low + 0.6 * fx
    mix[:, 0] = hp(mix[:, 0], 28)
    mix[:, 1] = hp(mix[:, 1], 28)
    mix = mix[: int(secs * SR)]
    fade = int(1.2 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
    mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.8) * 0.89
    beats = [round(i * beat, 4) for i in range(int(secs / beat) + 1)]
    return mix, {"style": style, "bpm": bpm, "beat": beat, "bar": bar, "beats": beats, "drop": drop_bar * bar, "seed": seed}


if __name__ == "__main__":
    style, secs, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    drop = float(sys.argv[5]) if len(sys.argv) > 5 else None
    ob = float(sys.argv[6]) if len(sys.argv) > 6 else 0
    mix, meta = render(style, secs, seed, drop, ob)
    sf.write(out, mix, SR, subtype="PCM_24")
    json.dump(meta, open(out.rsplit(".", 1)[0] + ".json", "w"), indent=1)
    print(out, meta["bpm"], meta["drop"])
