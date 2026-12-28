"""Project 02 · V5 music engine — original electronic productions (our own composition, sound design and mix; 0 USD).
Synths: Faust DSP compiled at render time inside DawDreamer (band-limited oscillators, Moog ladder filters, FM keys,
Karplus-Strong/modal plucks, formant voice), reverb: Dragonfly Hall/Plate VST3 (GPL, Ubuntu packages), drums synthesised
here (tuned kick, layered clap, hats, shaker, congas) — no third-party loops, no samples of anyone's songs.
Mix: kick-keyed sidechain, bus glue compression, parallel saturation, stereo widening of pads, master tilt EQ,
look-ahead limiter. Output: 48 kHz 24-bit WAV + JSON (bpm, beat, bar, sections, drop, accents, stems).
python music5.py <style> <out.wav> [seed]     styles: noir · apres · dream"""
import json
import sys
from pathlib import Path

import dawdreamer as daw
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt

SR = 48000
BLOCK = 256
DRAGON = Path("/usr/lib/vst3")

# ------------------------------------------------------------------ Faust instruments (freq/gain/gate → stereo)
HEAD = 'import("stdfaust.lib");\nfreq=hslider("freq",200,20,10000,0.01); gain=hslider("gain",0.5,0,1,0.001); gate=button("gate");\n'
INSTR = {
    # deep sub: sine + soft 2nd harmonic, tight envelope
    "sub": HEAD + 'env=en.adsr(0.004,0.08,0.85,0.08,gate);\nprocess=(os.osc(freq)+0.18*os.osc(2*freq)):ma.tanh:*(env*gain)<:_,_;',
    # deep-house pluck bass: saw+square through a Moog ladder with filter envelope
    "pbass": HEAD + 'env=en.adsr(0.003,0.22,0.25,0.09,gate); fe=en.adsr(0.001,0.12,0.0,0.08,gate);\n'
             'o=os.sawtooth(freq)*0.6+os.square(freq*0.5)*0.45+os.osc(freq*0.5)*0.5;\n'
             'process=o:ve.moog_vcf_2bn(0.55,120+1900*fe):*(env*gain):ma.tanh<:_,_;',
    # dark reese: detuned saws, slow-moving low-pass
    "reese": HEAD + 'env=en.adsr(0.02,0.3,0.8,0.25,gate); l=os.osc(0.23)*0.5+0.5;\n'
             'o=(os.sawtooth(freq*0.996)+os.sawtooth(freq*1.004)+os.osc(freq*0.5))/2.4;\n'
             'process=o:ve.moog_vcf_2bn(0.45,260+520*l):*(env*gain):ma.tanh<:_,_;',
    # wide supersaw pad (7 voices), slow filter LFO
    "pad": HEAD + 'env=en.adsr(0.45,0.8,0.8,1.2,gate); l=os.osc(0.11)*0.5+0.5;\n'
           'dt(i)=1+0.0035*(i-3);\nsaws=par(i,7,os.sawtooth(freq*dt(i))):>/(7);\n'
           'f=1400+2600*l;\nlft=saws:ve.moog_vcf_2bn(0.25,f); rgt=(par(i,7,os.sawtooth(freq*dt(6-i)*1.0015)):>/(7)):ve.moog_vcf_2bn(0.25,f*1.05);\n'
           'process=lft*env*gain, rgt*env*gain;',
    # melodic house pluck/lead: saw+square, snappy filter envelope
    "pluck": HEAD + 'env=en.adsr(0.002,0.32,0.0,0.25,gate); fe=en.adsr(0.001,0.16,0.08,0.2,gate);\n'
             'o=os.sawtooth(freq)*0.55+os.square(freq*1.002)*0.35+os.sawtooth(freq*2.003)*0.12;\n'
             'process=o:ve.moog_vcf_2bn(0.35,600+7800*fe):*(env*gain)<:_,_;',
    # FM electric piano (rhodes-like): carrier + decaying modulator, gentle tremolo
    "epiano": HEAD + 'env=en.adsr(0.002,1.4,0.25,0.5,gate); ie=en.adsr(0.001,0.6,0.15,0.4,gate);\n'
              'fm=sin(2*ma.PI*os.phasor(1,freq)+os.osc(freq)*3.0*ie);\n'
              'b=os.osc(freq*2)*0.08*ie; t=1+0.08*os.osc(4.2);\nprocess=(fm*0.7+b)*env*gain<:*(t),*(2-t);',
    # French-house chord stab: bright saws through a ladder; cutoff automated from Python ("cut")
    "stab": 'import("stdfaust.lib");\nfreq=hslider("freq",200,20,10000,0.01); gain=hslider("gain",0.5,0,1,0.001); gate=button("gate");\n'
            'cut=hslider("cut",1800,100,12000,1):si.smoo;\nenv=en.adsr(0.003,0.18,0.55,0.12,gate);\n'
            'o=(os.sawtooth(freq)+os.sawtooth(freq*1.006)+os.square(freq*0.998)*0.6)/2.6;\n'
            'process=o:ve.moog_vcf_2bn(0.3,cut):*(env*gain)<:_,_;',
    # kalimba / marimba: modal FM pluck (afro house)
    "kalimba": HEAD + 'env=en.adsr(0.001,0.55,0.0,0.4,gate); ie=en.adsr(0.001,0.08,0.0,0.05,gate);\n'
               'o=os.osc(freq+os.osc(freq*3.5)*freq*1.6*ie)*0.8+os.osc(freq*4.0)*0.12*ie;\n'
               'process=o*env*gain<:_,_;',
    # soft formant voice ("ooh/ah") for chops
    "vox": HEAD + 'env=en.adsr(0.04,0.3,0.6,0.35,gate); v=hslider("vowel",1,0,4,0.01);\n'
           'process=pm.SFFormantModelBP(1,v,0,freq,0.9)*env*gain<:_,_;',
}


def faust(engine, name, kind, voices=8):
    p = engine.make_faust_processor(name)
    p.set_dsp_string(INSTR[kind])
    p.num_voices = voices
    if not p.compile():
        raise SystemExit(f"faust compile failed: {kind}")
    return p


def render_part(kind, notes, dur, voices=8, auto=None):
    """notes: (midi, vel 0-127, start s, length s). auto: {param: np.array per sample}"""
    e = daw.RenderEngine(SR, BLOCK)
    p = faust(e, "p", kind, voices)
    for n, v, t, ln in notes:
        if t < dur:
            p.add_midi_note(int(n), int(v), float(t), float(ln))
    if auto:
        names = [d["name"] for d in p.get_parameters_description()]
        for k, arr in auto.items():
            nm = next(n for n in names if n.endswith("/" + k) or n == k)
            p.set_automation(nm, arr)
    e.load_graph([(p, [])])
    e.render(dur)
    return e.get_audio().T.astype(np.float64)


def dragonfly(x, kind="Hall", decay=2.6, size=36, predelay=18, wet=1.0, lowcut=180, highcut=9000):
    """100 % wet reverb return of stereo x (N,2) through Dragonfly VST3"""
    e = daw.RenderEngine(SR, BLOCK)
    pb = e.make_playback_processor("src", x.T.astype(np.float32))
    rv = e.make_plugin_processor("rv", str(DRAGON / f"Dragonfly{kind}Reverb.vst3"))
    names = {rv.get_parameter_name(i): i for i in range(rv.get_plugin_parameter_size())}

    def setp(n, v):
        if n in names:
            rv.set_parameter(names[n], v)
    # Dragonfly exposes normalised 0..1 parameters to hosts; map our physical values approximately
    setp("Dry Level", 0.0)
    setp("Early Level", 0.12)
    setp("Late Level", 0.5 * wet)
    setp("Size", min(1, max(0, (size - 10) / 50)))
    setp("Predelay", min(1, predelay / 100))
    setp("Decay", min(1, max(0, (decay - 0.1) / 9.9)))
    setp("Low Cut", min(1, lowcut / 200))
    setp("High Cut", min(1, highcut / 16000))
    setp("Width", 1.0)
    e.load_graph([(pb, []), (rv, ["src"])])
    e.render(len(x) / SR)
    y = e.get_audio().T.astype(np.float64)
    if len(y) < len(x):
        y = np.pad(y, ((0, len(x) - len(y)), (0, 0)))
    return y[: len(x)]


# ------------------------------------------------------------------ drums (synthesised)
rng = np.random.default_rng(1)


def env_exp(n, d):
    return np.exp(-np.arange(n) / (d * SR))


def hpf(x, f, o=2):
    return sosfilt(butter(o, f, "hp", fs=SR, output="sos"), x)


def lpf(x, f, o=2):
    return sosfilt(butter(o, f, "lp", fs=SR, output="sos"), x)


def bpf(x, a, b, o=2):
    return sosfilt(butter(o, [a, b], "bp", fs=SR, output="sos"), x)


def kick(tune=48.0, decay=0.42, punch=1.0, click=0.5):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = tune + (tune * 3.2 - tune) * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env_exp(n, decay) * punch
    cl = hpf(rng.standard_normal(n), 2500) * env_exp(n, 0.004) * click
    x = np.tanh(1.6 * (body + 0.25 * cl))
    return x / np.abs(x).max()


def clap():
    n = int(0.5 * SR)
    x = np.zeros(n)
    for k, g in ((0, 0.8), (0.011, 0.9), (0.022, 1.0)):
        i = int(k * SR)
        b = rng.standard_normal(n - i) * env_exp(n - i, 0.012 if k < 0.02 else 0.18)
        x[i:] += g * b
    x = bpf(x, 900, 3200)
    return x / np.abs(x).max()


def hat(open_=False):
    n = int((0.32 if open_ else 0.06) * SR)
    x = hpf(rng.standard_normal(n), 7200, 4) * env_exp(n, 0.09 if open_ else 0.016)
    # metallic partials
    t = np.arange(n) / SR
    met = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (5410, 7130, 8860, 10220)) * 0.08 * env_exp(n, 0.05 if open_ else 0.012)
    x = hpf(x + met, 6500)
    return x / np.abs(x).max()


def shaker():
    n = int(0.12 * SR)
    a = np.minimum(1, np.arange(n) / (0.025 * SR))
    x = bpf(rng.standard_normal(n), 5000, 11000) * a * env_exp(n, 0.03)
    return x / np.abs(x).max()


def conga(f=210.0, slap=False):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    ff = f * (1 + 0.35 * np.exp(-t / 0.012))
    x = np.sin(2 * np.pi * np.cumsum(ff) / SR) * env_exp(n, 0.16 if not slap else 0.06)
    x += bpf(rng.standard_normal(n), 1500, 5000) * env_exp(n, 0.006) * (0.6 if slap else 0.2)
    return x / np.abs(x).max()


def rim():
    n = int(0.08 * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 1650 * t) + 0.6 * np.sin(2 * np.pi * 820 * t)) * env_exp(n, 0.012)
    x += hpf(rng.standard_normal(n), 3000) * env_exp(n, 0.003) * 0.4
    return x / np.abs(x).max()


def riser(dur):
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    seg = 2048
    for i in range(0, n, seg):
        fc = 400 + 9000 * t[i] ** 2
        out[i:i + seg] = bpf(noise[i:i + seg], fc, min(fc * 1.8, 20000))
    return out * t ** 1.6 / (np.abs(out).max() + 1e-9)


def impact():
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-t / 0.06)) * t) * env_exp(n, 0.55)
    hiss = lpf(rng.standard_normal(n), 5000) * env_exp(n, 0.35) * 0.35
    return np.tanh(1.5 * (boom + hiss))


def place(buf, snd, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= len(buf) or i < 0:
        return
    m = min(len(snd), len(buf) - i)
    s = snd[:m] * g
    if s.ndim == 1:
        buf[i:i + m, 0] += s * np.sqrt(0.5 * (1 - pan))
        buf[i:i + m, 1] += s * np.sqrt(0.5 * (1 + pan))
    else:
        buf[i:i + m] += s


# ------------------------------------------------------------------ mix helpers
def sidechain(kick_times, n, beat, depth=0.75, release=0.22):
    g = np.ones(n)
    shape = 1 - depth * np.exp(-np.arange(int(beat * SR)) / (release * beat * SR))
    for t in kick_times:
        i = int(t * SR)
        seg = g[i:i + len(shape)]
        np.minimum(seg, shape[: len(seg)], out=seg)
    return g[:, None]


def glue(x, thr_db=-14, ratio=2.5, att=0.01, rel=0.15):
    lvl = np.sqrt(sosfilt(butter(1, 1 / (rel * 2 * np.pi), "lp", fs=SR, output="sos"), (x ** 2).mean(1)) + 1e-12)
    db = 20 * np.log10(lvl)
    over = np.maximum(0, db - thr_db)
    gr = -over * (1 - 1 / ratio)
    return x * (10 ** (gr / 20))[:, None]


def widen(x, amt=1.3):
    m = (x[:, 0] + x[:, 1]) / 2
    s = (x[:, 0] - x[:, 1]) / 2 * amt
    return np.stack([m + s, m - s], 1)


def tilt(x, low_db=1.5, high_db=1.0):
    lo = sosfilt(butter(2, 120, "lp", fs=SR, output="sos"), x, axis=0)
    hi = sosfilt(butter(2, 7000, "hp", fs=SR, output="sos"), x, axis=0)
    return x + lo * (10 ** (low_db / 20) - 1) + hi * (10 ** (high_db / 20) - 1)


def limiter(x, ceil_db=-1.0, look=0.005, rel=0.08):
    ceil = 10 ** (ceil_db / 20)
    from scipy.signal import resample_poly
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).reshape(-1, 4, 2).max(axis=(1, 2))[: len(x)]   # 4x true-peak estimate
    la = int(look * SR)
    pk = np.maximum.reduce([np.roll(pk, -k) for k in range(0, la, 8)])
    g = np.minimum(1, ceil / (pk + 1e-9))
    # smooth release
    a = np.exp(-1 / (rel * SR))
    out = np.empty_like(g)
    cur = 1.0
    for i in range(len(g)):
        cur = g[i] if g[i] < cur else a * cur + (1 - a) * g[i]
        out[i] = cur
    y = x * out[:, None]
    return np.clip(y, -ceil, ceil)


MASTER_LUFS = -10.5
# bus RMS targets in the drop (dBFS, before master) — kick reference -12
LEVELS = {"noir": dict(kick=-12.5, low=-14, tops=-23, perc=-27, music=-17, verb=-23, delay=-27),
          "apres": dict(kick=-12, low=-14, tops=-22, perc=-25, music=-16.5, verb=-24, delay=-28),
          "dream": dict(kick=-12.5, low=-13.5, tops=-24, perc=-21, music=-17, verb=-22, delay=-26)}


def shelf(x, f, db, kind):
    if abs(db) < 0.05:
        return x
    part = sosfilt(butter(2, f, "lp" if kind == "low" else "hp", fs=SR, output="sos"), x, axis=0)
    return x + part * (10 ** (db / 20) - 1)


def master_eq(x, target, max_db=4.0):
    """gentle shelves toward the reference band balance (measured), max ±4 dB per band group"""
    cur = band_energy(x)
    cur = 100 * cur / cur.sum()
    t = np.array(target, float)
    low_db = np.clip(10 * np.log10((t[0] + t[1]) / max(cur[0] + cur[1], 1e-3)), -max_db, max_db)
    hi_db = np.clip(10 * np.log10((t[3] + t[4]) / max(cur[3] + cur[4], 1e-3)), -max_db, max_db)
    y = shelf(shelf(x, 200, low_db, "low"), 3500, hi_db, "high")
    print("  master eq low %+.1f dB high %+.1f dB" % (low_db, hi_db), "bands", [round(v, 1) for v in cur])
    return y
BANDS = [(20, 60), (60, 250), (250, 2000), (2000, 6000), (6000, 16000)]
# target energy share per band (%) for the final mix — modern house masters, measured by audiocheck.py
# calibrated on the reference TikToks (audiocheck.py on the owner's recordings: Luxe/Maybach/courchevel/Jamesology)
TARGET = {"noir": [30, 30, 36, 3, 1], "apres": [36, 32, 28, 3, 1], "dream": [20, 28, 48, 3, 1]}


def band_energy(x):
    m = x.mean(1)
    F = np.abs(np.fft.rfft(m)) ** 2
    fr = np.fft.rfftfreq(len(m), 1 / SR)
    return np.array([F[(fr >= a) & (fr < b)].sum() for a, b in BANDS])


def balance(groups, target):
    """mix-by-measurement: non-negative least squares on group energy per band → gains that hit the target balance"""
    from scipy.optimize import nnls
    keys = list(groups)
    E = np.stack([band_energy(groups[k]) for k in keys], 1)       # bands × groups
    tot = E.sum()
    t = np.array(target, float) / 100 * tot
    w, _ = nnls(E / tot, t / tot)
    g = {k: float(np.clip(np.sqrt(max(wi, 1e-6)), 0.08, 6.0)) for k, wi in zip(keys, w)}
    sh = lambda M: [round(100 * v / M.sum(), 1) for v in M]
    print("  raw", {k: sh(E[:, i]) for i, k in enumerate(keys)}, "\n  mix before", sh(E.sum(1)), "after",
          sh(sum(E[:, i] * g[k] ** 2 for i, k in enumerate(keys))), "gains", {k: round(v, 2) for k, v in g.items()})
    return g


def hp_stereo(x, f):
    return sosfilt(butter(2, f, "hp", fs=SR, output="sos"), x, axis=0)


def lp_stereo(x, f):
    return sosfilt(butter(2, f, "lp", fs=SR, output="sos"), x, axis=0)


# ------------------------------------------------------------------ harmony helpers
def chord(root, q, inv=0):
    iv = {"min": [0, 3, 7], "maj": [0, 4, 7], "min7": [0, 3, 7, 10], "maj7": [0, 4, 7, 11], "sus2": [0, 2, 7],
          "add9": [0, 4, 7, 14], "m9": [0, 3, 7, 10, 14], "dom7": [0, 4, 7, 10]}[q]
    notes = [root + i for i in iv]
    for _ in range(inv):
        notes = notes[1:] + [notes[0] + 12]
    return notes


# ------------------------------------------------------------------ styles (original compositions)
STYLES = {
    # Dark Luxury — dark melodic house, F minor, rolling bass, hypnotic arp, wide dark pad
    "noir": dict(bpm=120, sections=[("hook", 2), ("build", 2), ("drop", 6), ("outro", 2)],
                 prog=[(53, "min7"), (49, "maj7"), (56, "maj"), (51, "dom7")],   # Fm7 Dbmaj7 Ab Eb7 (roots as midi)
                 kick_tune=43.7),
    # Après-ski — French/filter house, A major, pumping disco stabs, funky octave bass, vocal chops
    "apres": dict(bpm=124, sections=[("hook", 2), ("build", 1), ("drop", 4), ("ride", 2)],
                  prog=[(57, "maj7"), (54, "min7"), (50, "maj7"), (52, "dom7")],  # Amaj7 F#m7 Dmaj7 E7
                  kick_tune=55.0),
    # Dream — afro/melodic house, D dorian, kalimba ostinato, congas, warm pad, syncopated sub
    "dream": dict(bpm=120, sections=[("hook", 2), ("build", 1), ("drop", 5), ("ride", 2)],
                  prog=[(50, "m9"), (48, "add9"), (55, "maj"), (46, "maj7")],   # Dm9 Cadd9 G Bbmaj7
                  kick_tune=49.0),
}


def arrange(style, seed=1):
    S = STYLES[style]
    global rng
    rng = np.random.default_rng(seed)
    bpm = S["bpm"]
    beat = 60 / bpm
    bar = 4 * beat
    plan = [n for n, k in S["sections"] for _ in range(k)]
    nb = len(plan)
    dur = nb * bar + 3.0
    N = int(dur * SR)
    parts = {k: [] for k in ("sub", "pbass", "reese", "pad", "pluck", "epiano", "stab", "kalimba", "vox")}
    D = np.zeros((N, 2))      # drums (tops)
    KB = np.zeros((N, 2))     # kick
    P = np.zeros((N, 2))      # percussion (no sidechain)
    FX = np.zeros((N, 2))
    kicks, accents, starts = [], [], {}
    K = kick(S["kick_tune"], 0.38 if style != "noir" else 0.5)
    C, CH, OH, SH, RM = clap(), hat(), hat(True), shaker(), rim()
    for b, sec in enumerate(plan):
        t0 = b * bar
        if b == 0 or plan[b - 1] != sec:
            starts.setdefault(sec, round(t0, 3))
            if b > 0 and sec in ("drop",):
                place(FX, impact(), t0, 0.55)
                accents.append(round(t0, 3))
            elif b > 0:
                accents.append(round(t0, 3))
        root, q = S["prog"][b % 4]
        ch = chord(root, q)
        full = sec in ("drop", "ride")
        last_build = sec == "build" and (b + 1 < nb and plan[b + 1] != "build")
        # ---------------- drums
        for k in range(4):
            tq = t0 + k * beat
            kick_on = full or sec == "hook" or (sec == "build" and not (last_build and k >= 2)) or (sec == "outro" and k % 2 == 0)
            if style == "noir" and sec == "hook":
                kick_on = True
            if kick_on:
                place(KB, K, tq, 0.95)
                kicks.append(tq)
            if full and k in (1, 3):
                place(D, C, tq, 0.42, -0.05)
            if full or sec in ("hook", "build"):
                place(D, OH, tq + beat / 2, 0.20 if full else 0.12, 0.2)
            for s16 in range(4):
                if full or (sec == "build") or (sec == "hook" and style != "noir"):
                    place(D, CH, tq + s16 * beat / 4 + (0.012 if s16 % 2 else 0), (0.16 if s16 % 2 else 0.09), -0.25 if s16 % 2 else 0.25)
            if style in ("dream", "apres") and full:
                place(P, SH, tq + beat * 0.25, 0.18, 0.5)
                place(P, SH, tq + beat * 0.75, 0.22, 0.5)
            if style == "noir" and full and k in (0, 2):
                place(P, RM, tq + beat * 0.75, 0.16, -0.4)
        if style == "dream" and (full or sec == "build"):
            for j, (p, f, sl) in enumerate([(0.0, 196, False), (0.75, 262, True), (1.5, 196, False), (2.25, 330, False), (2.75, 262, True), (3.5, 196, False)]):
                place(P, conga(f, sl), t0 + p * beat, 0.32, -0.5 if j % 2 else 0.5)
        if last_build:  # snare/clap roll + riser
            for i in range(16):
                place(D, C, t0 + i * beat / 4, 0.12 + 0.03 * i, 0)
            place(FX, riser(bar), t0, 0.5)
        # ---------------- harmony
        if style == "noir":
            parts["pad"].append([(n, 70 if full else 55, t0, bar * 0.98) for n in ch])
            if sec != "outro":
                arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24, ch[2] + 12, ch[0] + 24, ch[1] + 12, ch[2] + 12]
                for i in range(16):
                    parts["pluck"].append([(arp[i % 8], 78 if full else 58, t0 + i * beat / 4, beat / 4 * 0.9)])
            if full or sec == "build":
                for i in range(16):
                    if i % 4 != 0:
                        parts["pbass"].append([(root - 12 + (12 if i % 4 == 2 else 0), 100, t0 + i * beat / 4, beat / 4 * 0.8)])
            parts["sub"].append([(root - 24, 100, t0, bar * 0.98)] if sec in ("hook", "outro") else [(root - 24, 85, t0 + k * beat, beat * 0.9) for k in range(4)])
            if sec == "hook" or sec == "outro":
                parts["reese"].append([(root - 12, 80, t0, bar * 0.98)])
            if full and b % 2 == 0:  # lead motif (original)
                for p, n, ln in ((0.0, 0, 0.75), (0.75, 3, 0.75), (1.5, 7, 0.5), (2.0, 10, 1.0), (3.25, 8, 0.75)):
                    parts["pluck"].append([(root + 24 + n, 96, t0 + p * beat, ln * beat)])
        elif style == "apres":
            # French-house stabs: on the "and" of each beat, pumping; cutoff opens through build→drop
            for k in range(4):
                for off in ((0.5,) if not full else (0.0, 0.5, 0.75)) if sec != "build" else (0.5,):
                    parts["stab"].append([(n + 12, 96, t0 + (k + off) * beat, beat * 0.22) for n in ch[:4]])
            parts["epiano"].append([(n + 12, 64, t0, bar * 0.9) for n in ch[:3]] if sec in ("hook", "ride") else [])
            if full or sec == "build":
                pat = [(0, 0), (0.5, 12), (1.0, 0), (1.75, 12), (2.0, 0), (2.5, 7), (3.0, 12), (3.5, 10)]
                for p, iv in pat:
                    parts["pbass"].append([(root - 12 + iv, 105, t0 + p * beat, beat * 0.32)])
                parts["sub"].append([(root - 24, 80, t0 + k * beat, beat * 0.45) for k in range(4)])
            if sec in ("hook", "drop") and b % 2 == 0:  # vocal chops "ah-oh" on chord tones (original rhythm)
                for p, n in ((0.0, ch[2]), (0.75, ch[1]), (1.5, ch[2] + 0), (2.5, ch[0] + 12), (3.0, ch[2])):
                    parts["vox"].append([(n + 12, 90, t0 + p * beat, beat * 0.55)])
            parts["pad"].append([(n, 40, t0, bar) for n in ch[:3]] if sec == "build" else [])
        else:  # dream
            parts["pad"].append([(n, 62 if full else 52, t0, bar * 0.99) for n in ch[:4]])
            ost = [0, 2, 1, 2, 0, 3, 1, 2]   # indexes into the chord, 8th notes (original ostinato)
            if sec != "outro":
                for i in range(8):
                    nn = ch[ost[i] % len(ch)] + 24
                    parts["kalimba"].append([(nn, 92 if full else 70, t0 + i * beat / 2 + (0.01 if i % 2 else 0), beat * 0.45)])
            if full or sec == "build":
                for p, iv, ln in ((0, 0, 0.7), (1.5, 0, 0.4), (2.0, 7, 0.4), (2.75, 10, 0.4), (3.25, 12, 0.6)):
                    parts["sub"].append([(root - 24 + iv, 100, t0 + p * beat, ln * beat)])
            if full and b % 2 == 1:
                for p, n in ((0.0, ch[2]), (1.0, ch[1]), (2.0, ch[3 % len(ch)]), (3.0, ch[2])):
                    parts["vox"].append([(n + 12, 70, t0 + p * beat, beat * 0.9)])
    return dict(S=S, bpm=bpm, beat=beat, bar=bar, plan=plan, dur=dur, N=N, parts=parts, D=D, KB=KB, P=P, FX=FX,
                kicks=kicks, accents=accents, starts=starts)


def render(style, seed=1):
    A = arrange(style, seed)
    beat, bar, N, dur = A["beat"], A["bar"], A["N"], A["dur"]
    stems = {}
    gains = {"noir": dict(sub=0.30, pbass=0.45, reese=0.6, pad=1.1, pluck=0.9, vox=0.5),
             "apres": dict(sub=0.25, pbass=0.5, stab=1.0, epiano=0.9, vox=0.8, pad=0.6),
             "dream": dict(sub=0.35, pad=1.0, kalimba=1.1, vox=0.7)}[style]
    for k, lst in A["parts"].items():
        notes = [n for grp in lst for n in grp]
        if not notes or k not in gains:
            continue
        auto = None
        if k == "stab":  # filter sweep: closed in hook, opening in build, open in drop, half in ride
            cut = np.zeros(int(dur * SR) + BLOCK)
            for b, sec in enumerate(A["plan"]):
                i0, i1 = int(b * bar * SR), int((b + 1) * bar * SR)
                if sec == "hook":
                    cut[i0:i1] = 900
                elif sec == "build":
                    cut[i0:i1] = np.linspace(900, 5200, i1 - i0)
                elif sec == "drop":
                    cut[i0:i1] = 6500
                else:
                    cut[i0:i1] = 2600
            cut[int(len(A["plan"]) * bar * SR):] = 2600
            auto = {"cut": cut.astype(np.float32)}
        x = render_part(k, notes, dur, 12 if k in ("pad", "stab", "epiano") else 8, auto)
        x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
        stems[k] = x * gains[k]
    sc = sidechain(A["kicks"], N, beat, 0.8 if style != "dream" else 0.6)
    music = np.zeros((N, 2))
    for k, x in stems.items():
        if k in ("pad", "stab", "pluck", "epiano", "reese", "kalimba", "vox"):
            music += x
    low = sum(stems.get(k, 0) for k in ("sub", "pbass"))
    low = low if isinstance(low, np.ndarray) else np.zeros((N, 2))
    # sends
    send = hp_stereo(sum(stems.get(k, 0) for k in ("pad", "pluck", "epiano", "vox", "kalimba", "stab") if k in stems), 250)
    hall = dragonfly(send, "Hall", decay=3.4 if style != "apres" else 2.2, size=44, predelay=22)
    plate = dragonfly(hp_stereo(A["D"], 600) * 0.5, "Plate", decay=1.2, size=20, predelay=8)
    # delay (dotted 8th ping-pong) on plucks / kalimba / vox
    dl = np.zeros((N, 2))
    src = sum(stems.get(k, 0) for k in ("pluck", "kalimba", "vox") if k in stems)
    if isinstance(src, np.ndarray):
        d = int(0.75 * beat * SR)
        acc = src * 0.0
        acc[d:, 1] += src[:-d, 0] * 0.35
        acc[2 * d:, 0] += src[:-2 * d, 1] * 0.22
        acc[3 * d:, 1] += src[:-3 * d, 0] * 0.12
        dl = lp_stereo(hp_stereo(acc, 300), 6000)
    music = widen(music, 1.35) * sc
    hall = hall * (0.6 + 0.4 * sc)
    low = np.tanh(1.3 * low * sc) / 1.1
    low = lp_stereo(low, 900)
    low = np.stack([low.mean(1)] * 2, 1)  # mono bass
    drums = glue(A["D"], -16, 3.0)
    perc = A["P"]
    # level by design (RMS in the drop, dBFS) — standard house balance: kick & bass lead, music sits below
    d0 = int((A["starts"].get("drop") or 0) * SR)
    d1 = d0 + int(4 * bar * SR)
    def rms_db(x):
        seg = x[d0:d1] if np.abs(x[d0:d1]).max() > 0 else x
        return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-12)
    T = LEVELS[style]
    buses = {"kick": A["KB"], "low": low, "tops": drums + 0.25 * plate, "perc": perc, "music": music,
             "verb": hall, "delay": dl}
    mix = np.zeros((N, 2))
    lv = {}
    for k, x in buses.items():
        if np.abs(x).max() < 1e-6 or k not in T:
            continue
        g = 10 ** ((T[k] - rms_db(x)) / 20)
        mix += g * x
        lv[k] = round(T[k], 1)
    mix += 0.5 * A["FX"]
    mix = master_eq(mix, TARGET[style])
    mix = hp_stereo(mix, 28)
    mix = tilt(mix, 1.5, 1.2)
    mix = glue(mix, -12, 1.8, rel=0.3)
    mix = mix / (np.percentile(np.abs(mix), 99.9) + 1e-9) * 0.9
    mix = np.tanh(1.15 * mix) / np.tanh(1.15)
    total = len(A["plan"]) * bar + 2.0
    mix = mix[: int(total * SR)]
    fade = int(1.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(mix)
    mix = mix * 10 ** ((MASTER_LUFS + 1.0 - lufs) / 20)   # +1 dB into the limiter
    mix = limiter(mix, -1.0)
    meta = {"style": style, "engine": "music5 (Faust/DawDreamer + Dragonfly)", "bpm": A["bpm"], "beat": beat, "bar": bar,
            "bars": len(A["plan"]), "plan": A["plan"], "sections": A["starts"], "accents": A["accents"],
            "drop": A["starts"].get("drop"), "duration": round(total, 3), "stems": sorted(stems)}
    return mix, meta


if __name__ == "__main__":
    style, out = sys.argv[1], sys.argv[2]
    mix, meta = render(style, int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    sf.write(out, mix, SR, subtype="PCM_24")
    json.dump(meta, open(out.rsplit(".", 1)[0] + ".json", "w"), indent=1)
    print(out, meta["bpm"], meta["duration"], "s", meta["sections"])
