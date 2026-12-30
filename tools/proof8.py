"""Fast composition proof: python proof8.py spec.json… → v8/proof/<id>.jpg (each shot: first / middle / last frame, 9:16 crop, no grade)."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import edit8 as e
P = e.V8 / "proof"; P.mkdir(exist_ok=True); w9, h9 = 180, 320


def one(a):
    s, bpm = a; dur = s["beats"] * 60 / bpm; sp = s.get("speed", 1); v0, v1 = sp if isinstance(sp, list) else (sp, sp); src = e.D / "footage" / f"sb_{e.cid(s['clip'])}.mp4"; o = []
    for u in (0, .5, .97):
        t = u * dur; ts = s["in"] + t * v0 + (v1 - v0) * t * t / (2 * dur)
        r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{ts:.2f}", "-i", str(src), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "3", "-"], capture_output=True).stdout
        if not r: o.append(np.zeros((h9, w9, 3), np.uint8)); continue
        f = cv2.imdecode(np.frombuffer(r, np.uint8), 1); h, w = f.shape[:2]; z = e.interp(s.get("zoom", 1), u); ch = h / z; cw = ch * 9 / 16
        if cw > w: cw = w; ch = w * 16 / 9
        x = int(np.clip(e.interp(s.get("x", .5), u) * w - cw / 2, 0, w - cw)); y = int(np.clip(e.interp(s.get("y", .5), u) * h - ch / 2, 0, h - ch)); g = f[y:y + int(ch), x:x + int(cw)]
        o.append(cv2.resize(g[:, ::-1] if s.get("flip") else g, (w9, h9), interpolation=cv2.INTER_AREA))
    im = np.hstack(o); cv2.putText(im, f"{s['clip']} {dur:.1f}s", (4, 22), 0, .6, (0, 255, 255), 2); return np.pad(im, ((0, 4), (0, 6), (0, 0)))


for sp in sys.argv[1:]:
    J = json.loads(Path(sp).read_text())
    with ThreadPoolExecutor(6) as ex: T = list(ex.map(one, [(s, J["bpm"]) for s in J["shots"]]))
    T += [np.zeros_like(T[0])] * (-len(T) % 4); cv2.imwrite(str(P / f"{J['id']}.jpg"), np.vstack([np.hstack(T[i:i + 4]) for i in range(0, len(T), 4)]), [1, 85])
