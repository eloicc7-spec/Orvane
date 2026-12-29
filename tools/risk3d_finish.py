"""Pilot D finishing: frames (67 %) → 1080×1920 master. python risk3d_finish.py <frames_dir> <out.mp4>
Missing odd frames of the slow hold are motion-interpolated (DIS optical flow); bloom, fine sharpening, grain, discreet mark, silent track."""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent)); import edit7 as e
src, out = Path(sys.argv[1]), sys.argv[2]; N, W, H = 390, 1080, 1920; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); filled = 0


def rd(k): return cv2.imread(str(src / f"f{k:04d}.png"))


def mid(a, b):
    ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)); f = dis.calc(ga, gb, None); g = dis.calc(gb, ga, None); h, w = ga.shape
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.addWeighted(cv2.remap(a, X - f[..., 0] / 2, Y - f[..., 1] / 2, 1, borderMode=2), .5, cv2.remap(b, X - g[..., 0] / 2, Y - g[..., 1] / 2, 1, borderMode=2), .5, 0)


tp = e.V / "tmp" / "d_mark.png"; tp.parent.mkdir(exist_ok=True); e.text_png({"t": "ORVANE", "style": "mark", "y": 1560, "line": True}, tp)
T = np.asarray(Image.open(tp)).astype(np.float32); ta = T[..., 3:] / 255; tc = T[..., 2::-1] / 255; rng = np.random.default_rng(7)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-vf", "setsar=1", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for k in range(N):
    f = rd(k)
    if f is None: a, b = rd(k - 1), rd(k + 1); assert a is not None and b is not None, k; f = mid(a, b); filled += 1
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255; f = np.clip(f + .45 * (f - cv2.GaussianBlur(f, (0, 0), 1.4)), 0, 1)
    s = cv2.resize(f, (W // 8, H // 8), interpolation=cv2.INTER_AREA); b = np.clip(s - .62, 0, 1); f += cv2.resize(cv2.GaussianBlur(b, (0, 0), 5) * .5 + cv2.GaussianBlur(b, (0, 0), 16) * .5, (W, H)) * np.array([.45, .7, 1], np.float32)
    m = np.clip((k - 300) / 12, 0, 1) * np.clip((364 - k) / 6, 0, 1)
    if m: f = f * (1 - ta * m) + tc * ta * m
    f += cv2.resize(rng.normal(0, .012, (H // 2, W // 2, 1)).astype(np.float32), (W, H))[..., None]
    enc.stdin.write((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print(out, N, "frames", filled, "interpolated")
