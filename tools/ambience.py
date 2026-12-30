"""Natural ambience beds for V8 (no music): python ambience.py C|D|F out.wav — CC0 field recordings (Freesound 376796, 517945, 610325, 864103) + filtered noise wind."""
import subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 48000; A = "/home/user/p02data/v8/audio/fs/"; rng = np.random.default_rng(7)


def rd(n, t, d):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-t", str(d), "-i", f"{A}{n}.mp3", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); return x / (np.sqrt((x ** 2).mean()) + 1e-9) * .1


def flt(x, k, f): return sosfilt(butter(2, f, k, fs=SR, output="sos"), x, axis=0)


def wind(d, lo, hi, rate=.25):
    n = int(d * SR); x = flt(rng.normal(0, 1, (n, 2)), "band", [lo, hi]); k = np.interp(np.arange(n) / SR, np.arange(0, d + 1 / rate, 1 / rate), rng.uniform(.35, 1, int(d * rate) + 2)[: len(np.arange(0, d + 1 / rate, 1 / rate))]); x *= k[:, None]; return x / np.sqrt((x ** 2).mean()) * .1


def add(m, x, t, g, fi=.4, fo=.6):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR); x[:a] *= np.linspace(0, 1, a)[:, None] ** 1.5; x[-b:] *= np.linspace(1, 0, b)[:, None] ** 1.5; i = int(t * SR); e = min(len(m), i + len(x)); m[i:e] += x[: e - i] * g


k, o = sys.argv[1:3]; T = {"C": 21.6, "D": 18.0, "F": 16.5}[k]; m = np.zeros((int(T * SR), 2), np.float64)
if k == "F": add(m, rd("376796", 2, 16.5), 0, .55, 1.2, 1.4); add(m, flt(rd("517945", 6, 5.5), "low", 1400), 0, .7, .8, 1.5); add(m, wind(6, 120, 700), 11, .16, 1.5, 1.5)
if k == "D": add(m, flt(rd("610325", 10, 18), "low", 900), 0, .75, .5, 1.0); add(m, wind(5, 150, 1100, 1.2), 6.6, .75, 1.5, 1.6); add(m, flt(rd("610325", 40, 7), "low", 4500), 11.2, .45, 2.5, 1.2); add(m, wind(18, 40, 160), 0, .35, .5, 1.5)
if k == "C":
    c = float(sys.argv[3]) if len(sys.argv) > 3 else 7.3
    add(m, rd("517945", 1, c + .1), 0, .85, .3, .05); add(m, wind(c, 200, 1200, .8), 0, .25, .3, .1); add(m, rd("864103", .1, 7.5), c - .1, 1.1, .02, 1.8); add(m, flt(rd("864103", 8, 7), "low", 500), c, .5, .3, 2.5); add(m, rd("376796", 1, 5), 12.0, .45, 1.2, 2.0); add(m, wind(8.6, 160, 900, .4), 13.0, .55, 1.6, 1.4)
m = m / np.abs(m).max() * (.42 if k == "C" else .3); wavfile.write(o, SR, (np.clip(m, -1, 1) * 32767).astype(np.int16)); print(o, T, round(20 * np.log10(np.sqrt((m ** 2).mean())), 1), "dB RMS")
