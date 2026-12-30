"""V12-D finish: python domino3d_finish.py <frames_dir> <out.mp4> [k,k,…] — 24 fps renders → 1080×1920 silent master: Lanczos, unsharp, bloom, light rays from the sun, richer dawn, grain, texts.
A frame list writes stills <out>_kkkk.jpg instead."""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D, OUT = Path(sys.argv[1]), sys.argv[2]; ST = [int(k) for k in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
W, H, N, FPS = 1080, 1920, 268, 24; rng = np.random.default_rng(12); IV = np.float32((.88, .925, .945)); YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
ramp = lambda k, a, b: float(np.clip((k - a) / max(b - a, 1), 0, 1)); G = cv2.GaussianBlur


def txt(lines, sz, lead=1.24):
    f = ImageFont.truetype("/home/user/p02data/fonts/Anton-Regular.ttf", sz); im = Image.new("L", (W, int(sz * lead * len(lines) + sz)), 0); d = ImageDraw.Draw(im)
    for i, t in enumerate(lines): d.text(((W - d.textlength(t, font=f)) / 2, i * sz * lead), t, font=f, fill=255)
    return np.asarray(im, np.float32)[..., None] / 255


T1, T2 = txt(["EMPIEZA", "PEQUEÑO."], 170), txt(["NO TE", "DETENGAS."], 138)


def put(f, a, y, o):
    if o > 0: h = a.shape[0]; f[y:y + h] = f[y:y + h] * (1 - a * o) + IV * a * o


def frame(k):
    f = cv2.resize(cv2.imread(str(D / f"{k:04d}.png")), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    f = np.clip(f + .5 * (f - G(f, (0, 0), 1.8)), 0, 1)
    if k >= 142:                                                                   # dawn: pull the pink sky to amber; rays spread from the sun once the last door is down
        pink = np.clip((f[..., 2] - f[..., 1]) * 4, 0, 1) * np.clip(f[..., 0] * 2.4, 0, 1); f[..., 0] *= 1 - .34 * pink; f[..., 1] *= 1 - .06 * pink; f = np.clip(f, 0, 1)
        s = cv2.resize(np.clip(f - .72, 0, 1), (270, 480), interpolation=cv2.INTER_AREA); m = s.max(2); on = ramp(k, 186, 222)
        if on and m.max() > .15:
            m2 = m * (m > .22); w = m2.sum() + 1e-6; cx, cy = (m2.sum(0) * np.arange(270)).sum() / w, (m2.sum(1) * np.arange(480)).sum() / w; r = s.copy()
            for z in (1.03, 1.06, 1.12, 1.24, 1.48): r = (r + cv2.warpAffine(r, np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (270, 480))) / 2
            f = 1 - (1 - f) * (1 - np.clip(cv2.resize(G(r, (0, 0), 1.5), (W, H)) * np.float32((.50, .82, 1.0)) * .6 * on, 0, 1))
    s = cv2.resize(np.clip(f - .60, 0, 1), (270, 480), interpolation=cv2.INTER_AREA); b = G(s, (0, 0), 5) + .8 * G(s, (0, 0), 20); f = 1 - (1 - f) * (1 - np.clip(cv2.resize(b, (W, H)) * .55, 0, 1))
    if 34 <= k < 96: f = np.clip(f * 1.35, 0, 1) ** .92
    put(f, T1, 1300, ramp(k, -2, 1) * (1 - ramp(k, 30, 33))); put(f, T2, 370, ramp(k, 222, 225) * (1 - ramp(k, 264, 267)))
    f += rng.normal(0, .010, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1); return (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)


if ST:
    for k in ST: cv2.imwrite(f"{OUT}_{k:04d}.jpg", frame(k))
    sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-threads", "3", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(N / FPS), "-vf", "setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-maxrate", "20M", "-bufsize", "30M", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for k in range(N): p.stdin.write(frame(k).tobytes())
p.stdin.close(); sys.exit(p.wait())
