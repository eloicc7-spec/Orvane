"""Objective music QA: loudness (LUFS via ffmpeg ebur128), true-peak, band balance (% energy per band), crest factor,
stereo correlation, silence gaps, spectrogram PNG. Compare our tracks with reference segments by band balance.
python audiocheck.py <wav> [start end] [--png out.png]"""
import json, subprocess, sys
import numpy as np, soundfile as sf
BANDS = [("sub", 20, 60), ("bass", 60, 250), ("lowmid", 250, 2000), ("presence", 2000, 6000), ("air", 6000, 16000)]
def analyse(f, a=None, b=None, png=None):
    x, sr = sf.read(f, always_2d=True)
    if a is not None: x = x[int(a * sr):int(b * sr)]
    m = x.mean(1)
    F = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2; fr = np.fft.rfftfreq(len(m), 1 / sr)
    tot = F[(fr > 20) & (fr < 16000)].sum()
    bands = {n: round(100 * F[(fr >= lo) & (fr < hi)].sum() / tot, 1) for n, lo, hi in BANDS}
    rms = np.sqrt((m ** 2).mean()); crest = 20 * np.log10(np.abs(m).max() / (rms + 1e-12))
    corr = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]) if x.shape[1] > 1 else 1.0
    cmd = ["ffmpeg", "-nostdin", "-v", "info"] + (["-ss", str(a), "-t", str(b - a)] if a is not None else []) + ["-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True).stderr
    I = [l for l in out.splitlines() if l.strip().startswith("I:")][-1].split()[1]
    tp = [l for l in out.splitlines() if l.strip().startswith("Peak:")][-1].split()[1]
    fr_ = int(0.05 * sr); env = np.sqrt(np.convolve(m ** 2, np.ones(fr_) / fr_, "same"))
    gaps = float((env < 10 ** (-50 / 20)).sum() / sr)
    if png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        plt.figure(figsize=(9, 3)); plt.specgram(m, NFFT=4096, Fs=sr, noverlap=2048, cmap="magma", vmin=-120)
        plt.yscale("symlog", linthresh=200); plt.ylim(30, 16000); plt.title(f); plt.tight_layout(); plt.savefig(png, dpi=80); plt.close()
    return {"file": f.split("/")[-1], "lufs": float(I), "true_peak_dbfs": float(tp), "crest_db": round(crest, 1), "stereo_corr": round(corr, 2), "silence_s": round(gaps, 2), "bands_pct": bands}
if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    png = sys.argv[sys.argv.index("--png") + 1] if "--png" in sys.argv else None
    if png in args: args.remove(png)
    a, b = (float(args[1]), float(args[2])) if len(args) > 2 else (None, None)
    print(json.dumps(analyse(args[0], a, b, png)))
