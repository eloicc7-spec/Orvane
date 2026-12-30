"""ORVANE V9 editor = edit8 + freeze frames as photographs, an adjustable beat grid and texts timed in beats.
python edit9.py <spec.json> [--draft] [--bpm N] [--offset S]  → /home/user/p02data/v9/renders/<id>.mp4 (silent)
--bpm re-times every cut and text to another song; --offset adds S seconds before the first beat (first shot starts earlier).
clip "VC12" = survey sheet + index, "352908914" = stock id, "=VC12" = one frame of that clip at "in" (photograph), "=ph/0185" = photo preview.
shot.push = total scale drift of a photograph (default .035). shot.black = hold black. texts: b0/b1 (beats) or t0/t1 (s); fi/fo in s."""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import edit8 as e
import check_v9 as c9
P9 = Path("/home/user/p02data/v9"); e.OUT = P9 / "renders"; e.OUT.mkdir(parents=True, exist_ok=True); e.V = P9; (P9 / "tmp").mkdir(exist_ok=True); e.VER = 9
_load = e.load
e.cid = lambda c: c if c.startswith("#") else c9.cid(c)


def load(clip, t0, dur):
    if clip.startswith("#"): return np.zeros((3, 1080, 1920, 3), np.uint8), 30
    if not clip.startswith("="): return _load(clip, t0, dur)
    c = clip[1:].split("@")[0]
    if c.startswith("ph/"): f = cv2.imread(str(P9 / f"{c}.jpg"))
    else:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", str(e.D / "footage" / f"sb_{c9.cid(c)}.mp4"), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "bmp", "-"], capture_output=True).stdout
        f = cv2.imdecode(np.frombuffer(r, np.uint8), 1)
    n = int(dur * 30) + 8; return np.broadcast_to(f, (n, *f.shape)), 30


e.load = load


def prep(p, bpm=None, off=0):
    s = json.loads(Path(p).read_text()); s["bpm"] = bpm or s["bpm"]; b = 60 / s["bpm"]
    s["shots"][0]["beats"] += off / b
    for x in s["shots"]:
        x["clip"] = x["clip"].replace(" ", "")
        if x["clip"].startswith("=") and "zoom" not in x: q = x.get("push", .035); x["zoom"] = [[0, 1.0], [1, 1 + q]] if q >= 0 else [[0, 1 - q], [1, 1.0]]
        elif x["clip"].startswith("=") and not isinstance(x["zoom"], list): z = x["zoom"]; x["zoom"] = [[0, z], [1, z * (1 + x.get("push", .035))]]
    for t in s.get("texts", []):
        for a, k in (("b0", "t0"), ("b1", "t1")):
            if a in t: t[k] = round(t.pop(a) * b + off, 3)
    return s


if __name__ == "__main__":
    a = sys.argv; g = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    s = prep(a[1], g("--bpm", 0.0) or None, g("--offset", 0.0)); q = P9 / "tmp" / Path(a[1]).name; q.write_text(json.dumps(s)); e.build(q, "--draft" in a)
    Path(a[1]).with_suffix(".edl.json").write_text(q.with_suffix(".edl.json").read_text())
