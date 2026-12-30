"""V9-D finish: python shell3d_finish.py <frames_dir> <out.mp4> [k,k,…] — 24 fps renders → 1080×1920 silent master: Lanczos, unsharp, bloom, grain, day counter, closing line.
A frame list writes stills <out>_kkkk.jpg instead (to proof the texts on finished frames)."""
import subprocess, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ES = "--es" in sys.argv; ES and sys.argv.remove("--es")      # --es: Spanish texts
V11 = "--v11" in sys.argv; V11 and sys.argv.remove("--v11")   # --v11: tighter opening (starts at frame 12, day 2 runs 1.6× until its line appears); texts stay tied to the source frame
D, OUT = Path(sys.argv[1]), sys.argv[2]; ST = [int(k) for k in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
W, H, N, FPS = 1080, 1920, 456, 24; FT = Path("/home/user/p02data/fonts"); rng = np.random.default_rng(9); MEMO = {}
IV, GO = np.float32((.88, .925, .945)), np.float32((.40, .70, .92))


def txt(t, font, sz, tr):
    if (t, font, sz) in MEMO: return MEMO[t, font, sz]
    f = ImageFont.truetype(str(FT / font), sz); font[:4] == "Mont" and f.set_variation_by_axes([600]); m = ImageDraw.Draw(Image.new("L", (4, 4))); fig = max(m.textlength(c, font=f) for c in "0123456789")
    ws = [(fig if c.isdigit() else m.textlength(c, font=f)) + sz * tr for c in t]; im = Image.new("L", (int(sum(ws) - sz * tr) + 40, int(sz * 1.7)), 0); d = ImageDraw.Draw(im); x = 20    # figures share one width: the counter does not jump
    for c, w in zip(t, ws): d.text((x + (w - sz * tr - m.textlength(c, font=f)) / 2, sz * .2), c, font=f, fill=255); x += w
    MEMO[t, font, sz] = np.asarray(im, np.float32)[..., None] / 255; return MEMO[t, font, sz]


def put(f, a, y, c, o):
    if o <= 0: return
    h, w = a.shape[:2]; x = int((W - w) / 2); y = int(y); al = a * o; f[y:y + h, x:x + w] = f[y:y + h, x:x + w] * (1 - al) + c * al


ramp = lambda k, a, b: float(np.clip((k - a) / max(b - a, 1), 0, 1)); env = lambda k, a, b, i=5, o=5: ramp(k, a, a + i) * (1 - ramp(k, b - o, b))
day = lambda n: txt(f"{'DÍA' if ES else 'DAY'} {n}", "Montserrat.ttf", 58, .30); big = lambda t: txt(t, "BodoniModa.ttf", 92, .01)


def frame(k):
    f = cv2.resize(cv2.imread(str(D / f"{k:04d}.png")), (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    f = np.clip(f + .5 * (f - cv2.GaussianBlur(f, (0, 0), 1.8)), 0, 1); f = np.clip(f * 1.12, 0, 1) ** .94
    s = cv2.resize(np.clip(f - .60, 0, 1), (270, 480), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(s, (0, 0), 5) + .8 * cv2.GaussianBlur(s, (0, 0), 20); f = 1 - (1 - f) * (1 - np.clip(cv2.resize(b, (W, H)) * .8, 0, 1))
    Y = 1435
    if k < 54: put(f, day(1), Y, IV, env(k, -5, 53))
    elif k < 116: put(f, day(2), Y, IV, env(k, 55, 115)); put(f, txt("NO PASA NADA." if ES else "NOTHING HAPPENS.", "Montserrat.ttf", 34, .30), Y + 95, IV * .8, env(k, 98, 115))
    elif k < 204: put(f, day(int(3 + 96 * ((k - 116) / 87) ** 1.8)), Y, IV, 1)
    elif k < 258: put(f, day(100), Y, GO, env(k, 204, 257, 1, 4))
    elif k < 350: put(f, day(int(101 + 263 * ((k - 258) / 91) ** 1.5)), Y, GO, 1)
    else: put(f, day(365), Y, GO, env(k, 352, 396, 3, 6)); put(f, big("Nadie vio el trabajo." if ES else "No one saw the work."), 1350, IV, env(k, 400, 455, 9, 5)); put(f, txt("DISCIPLINA" if ES else "DISCIPLINE", "Montserrat.ttf", 40, .42), 1490, GO, env(k, 412, 455, 9, 5))
    f += rng.normal(0, .010, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1); return (np.clip(f, 0, 1) * 255 + .5).astype(np.uint8)


if ST:
    for k in ST: cv2.imwrite(f"{OUT}_{k:04d}.jpg", frame(k))
    sys.exit()
SEQ = [*range(12, 54), *(int(54 + 1.6 * i) for i in range(28)), *range(98, N)] if V11 else range(N)
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(len(SEQ) / FPS), "-vf", "setsar=1,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-maxrate", "20M", "-bufsize", "30M", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for k in SEQ: p.stdin.write(frame(k).tobytes())
p.stdin.close(); sys.exit(p.wait())
