"""Project 02 code-made illustrations (labelled ILLUSTRATION on screen). 0 USD, Pillow + numpy + FFmpeg.
b01_lift  : line-art tower cross-section; a car rides the car lift up to its own garage beside the living room.
b02_sky   : fibre-optic stars set one by one into dark leather, then the whole "sky" twinkles.
Usage: python illus.py b01_lift|b02_sky out.mp4"""
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
GOLD, IVORY, NAVY = (232, 194, 122), (242, 237, 228), (12, 20, 30)
SERIF = "/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf"
LIGHT = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
P02 = Path(__file__).resolve().parents[1]


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def writer(out, n):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-frames:v", str(n), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)


def b01_lift(out, sec=9.0):
    n = int(sec * FPS)
    p = writer(out, n)
    f_s, f_l = ImageFont.truetype(SERIF, 46), ImageFont.truetype(LIGHT, 30)
    x0, x1, top, bot = 300, 780, 330, 1720
    floors = 24
    fh = (bot - top) / floors
    shaft = (x0 + 30, x0 + 150)
    target = 6  # garage floor (counted from top) — illustrative, not a real floor number
    for i in range(n):
        t = i / FPS
        bg = Image.new("RGB", (W, H), NAVY)
        d = ImageDraw.Draw(bg)
        for k in range(0, H, 6):  # subtle vertical gradient
            c = int(10 + 18 * k / H)
            d.line([(0, k), (W, k)], fill=(c, c + 8, c + 18))
        draw_k = ease(t / 1.6)
        d.rectangle([x0, top, x0 + (x1 - x0) * draw_k, bot], outline=GOLD, width=3)
        for f in range(1, floors):
            y = top + f * fh
            if f / floors < draw_k:
                d.line([(x0, y), (x1, y)], fill=(70, 80, 92), width=1)
        d.rectangle([shaft[0], top, shaft[1], bot], outline=(150, 130, 90), width=2)
        gy = top + target * fh
        d.rectangle([shaft[1], gy, shaft[1] + 230, gy + fh], outline=GOLD, width=3)                 # garage
        d.rectangle([shaft[1] + 230, gy, x1, gy + fh], outline=IVORY, width=2)                       # living room
        d.line([(shaft[1] + 230, gy + 6), (shaft[1] + 230, gy + fh - 6)], fill=(120, 200, 230), width=4)  # glass wall
        k = ease((t - 1.8) / 4.6)
        cy = bot - 40 - (bot - 40 - (gy + fh - 20)) * k
        cx = shaft[0] + 10
        if t > 6.6:  # slide into the garage
            cx = shaft[0] + 10 + (shaft[1] + 60 - shaft[0] - 10) * ease((t - 6.6) / 1.2)
        d.rounded_rectangle([cx, cy - 26, cx + 100, cy], 8, fill=GOLD)
        d.rounded_rectangle([cx + 22, cy - 44, cx + 74, cy - 24], 6, fill=GOLD)
        for wx in (cx + 20, cx + 80):
            d.ellipse([wx - 10, cy - 8, wx + 10, cy + 12], fill=NAVY, outline=GOLD, width=3)
        a = int(255 * ease((t - 2.2) / 0.6))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        o = ImageDraw.Draw(ov)
        o.text((x1 + 30, gy - 6), "your garage", font=f_l, fill=GOLD + (a,))
        o.text((x1 + 30, gy + 30), "your living room", font=f_l, fill=IVORY + (a,))
        o.text((shaft[0] - 10, bot + 24), "car lift", font=f_l, fill=(200, 180, 140, a))
        o.text((W / 2, 230), "60 floors. One elevator for the car.", font=f_s, fill=IVORY + (int(255 * ease((t - 0.4) / 0.6)),), anchor="mm")
        bg = Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB")
        p.stdin.write(bg.tobytes())
    p.stdin.close()
    p.wait()


def b02_sky(out, sec=9.0):
    n = int(sec * FPS)
    p = writer(out, n)
    src = P02 / "footage" / "B02_leather.mp4"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "2", "-i", str(src), "-frames:v", "1", "-vf",
                          "crop=ih*9/16:ih,scale=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    leather = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
    lum = leather.mean(2, keepdims=True)
    dark = (lum * 0.22 * np.array([0.55, 0.65, 1.0]) + np.array([6, 8, 16]))  # dyed midnight-blue leather
    rng = random.Random(7)
    stars = [(rng.uniform(40, W - 40), rng.uniform(40, H - 40), rng.uniform(0.5, 1.0), rng.uniform(0, 6.28), rng.uniform(0.8, 2.2)) for _ in range(520)]
    order = sorted(range(len(stars)), key=lambda j: stars[j][1] * 0.6 + stars[j][0] * 0.4)
    for i in range(n):
        t = i / FPS
        z = 1.0 + 0.06 * ease(t / sec)
        im = Image.fromarray(np.clip(dark, 0, 255).astype(np.uint8))
        if z > 1:
            cw, ch = int(W / z), int(H / z)
            im = im.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BICUBIC)
        glow = Image.new("RGB", (W, H), (0, 0, 0))
        g = ImageDraw.Draw(glow)
        shown = int(len(stars) * ease((t - 0.3) / 5.5))
        for j in order[:shown]:
            x, y, b, ph, sp = stars[j]
            x = W / 2 + (x - W / 2) * z
            y = H / 2 + (y - H / 2) * z
            tw = 0.55 + 0.45 * math.sin(t * sp * 2 + ph)
            v = int(255 * b * tw)
            r = 2 if b > 0.85 else 1
            g.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, int(v * 0.95)))
        halo = glow.filter(ImageFilter.GaussianBlur(4))
        a = np.asarray(im, np.float32) + np.asarray(glow, np.float32) + np.asarray(halo, np.float32) * 1.6
        p.stdin.write(np.clip(a, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    {"b01_lift": b01_lift, "b02_sky": b02_sky}[sys.argv[1]](sys.argv[2])
    print("ok", sys.argv[2])
