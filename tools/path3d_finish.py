"""V8 D finish: python path3d_finish.py <frames_dir> <out.mp4> [audio.wav] — 24 fps renders → 1080×1920 master: Lanczos ×2, unsharp, highlight bloom, grain, tracked labels (shot 1), closing phrase."""
import json, subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = Path(sys.argv[1]); OUT = sys.argv[2]; AU = sys.argv[3] if len(sys.argv) > 3 else None; W, H, N, FPS = 1080, 1920, 432, 24; FT = Path("/home/user/p02data/fonts"); rng = np.random.default_rng(4)


def txt(t, font, sz, tr, key=()):
    f = ImageFont.truetype(str(FT / font), sz); m = ImageDraw.Draw(Image.new("L", (4, 4))); ws = [m.textlength(c, font=f) + sz * tr for c in t]; im = Image.new("L", (int(sum(ws)) + 40, int(sz * 1.7)), 0); d = ImageDraw.Draw(im); x = 20
    for c, w in zip(t, ws): d.text((x, sz * .2), c, font=f, fill=255); x += w
    return np.asarray(im, np.float32)[..., None] / 255


def put(f, a, cx, y, c, o):
    if o <= 0: return
    h, w = a.shape[:2]; x = int(cx - w / 2); y = int(y); x0, x1, y0, y1 = max(x, 0), min(x + w, W), max(y, 0), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    al = a[y0 - y:y1 - y, x0 - x:x1 - x] * o; f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - al) + np.float32(c) * al


ramp = lambda k, a, b: float(np.clip((k - a) / max(b - a, 1), 0, 1)); IV = (.90, .937, .957); LAB = {"hm": (txt("MOTIVACIÓN", "Montserrat.ttf", 27, .26), (.55, .62, .98)), "hd": (txt("DISCIPLINA", "Montserrat.ttf", 27, .26), (.60, .82, .96))}
L1, L2, MK = txt("La motivación empieza.", "BodoniModa.ttf", 70, .01), txt("La disciplina continúa.", "BodoniModa.ttf", 70, .01), txt("ORVANE", "BodoniModa.ttf", 30, .42)
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *(["-i", AU] if AU else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]), "-map", "0:v", "-map", "1:a", "-t", str(N / FPS), "-af", "apad", "-ar", "48000", "-ac", "2", "-vf", "setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-maxrate", "20M", "-bufsize", "30M", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for k in range(N):
    f = cv2.resize(cv2.imread(str(D / f"f{k:04d}.png")), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    f = np.clip(f + .45 * (f - cv2.GaussianBlur(f, (0, 0), 1.8)), 0, 1); s = cv2.resize(np.clip(f - .62, 0, 1), (270, 480), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(s, (0, 0), 5) + .7 * cv2.GaussianBlur(s, (0, 0), 18); f = 1 - (1 - f) * (1 - np.clip(cv2.resize(b, (W, H)) * .75, 0, 1))
    if k < 84:
        P = json.loads((D / f"f{k:04d}.json").read_text()); o = ramp(k, 14, 26) * (1 - ramp(k, 66, 80))
        for n, (a, c) in LAB.items():
            if P.get(n): q = P[n]; X, Y = q[0] * (W if q[0] <= 2 else W / 540), q[1] * (H if q[1] <= 2 else H / 960); put(f, a, np.clip(X, 190, W - 190), Y - 120, c, o)
    put(f, L1, W / 2, 470, IV, ramp(k, 330, 344) * (1 - ramp(k, 420, 430))); put(f, L2, W / 2, 580, (.42, .70, .87), ramp(k, 356, 372) * (1 - ramp(k, 420, 430))); put(f, MK, W / 2, 1640, IV, .85 * ramp(k, 392, 404) * (1 - ramp(k, 422, 431)))
    f += rng.normal(0, .011, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1) * .8; p.stdin.write((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
p.stdin.close(); sys.exit(p.wait())
