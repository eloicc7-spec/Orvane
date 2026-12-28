"""Project 02 v4 original motion graphics (Winning Mentality line): minimal white-on-black figure stories with a
single gold accent. Our own drawings in code (PIL), no templates, no third-party assets.
python gfx4.py <scene> <seconds> <out.mp4>   scenes: alarm · walk · stairs · summit · black"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FONTS = Path("/home/user/p02data/fonts")
WHITE, GREY, DIM, GOLD = (240, 238, 232), (120, 120, 118), (52, 52, 52), (214, 178, 106)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def figure(d, x, y, s=1.0, col=WHITE, phase=None, pose="stand"):
    """stick figure, feet at (x, y); phase animates the walk; pose: stand · walk · fall · arms"""
    hr = 16 * s
    body = 70 * s
    leg = 62 * s
    hx, hy = x, y - leg - body - hr
    lw = max(3, int(7 * s))
    if pose == "fall":
        d.ellipse([x - 90 * s - hr, y - hr * 2 - 4, x - 90 * s + hr, y - 4], fill=col)
        d.line([x - 70 * s, y - 14 * s, x + 60 * s, y - 10 * s], fill=col, width=lw)
        d.line([x + 60 * s, y - 10 * s, x + 110 * s, y - 2], fill=col, width=lw)
        return
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col)
    sx, sy = x, y - leg - body
    d.line([sx, sy, x, y - leg], fill=col, width=lw)
    a = math.sin(phase) * 0.55 if phase is not None else 0.0
    for sgn in (1, -1):
        ang = sgn * a
        d.line([x, y - leg, x + math.sin(ang) * leg, y - leg + math.cos(ang) * leg], fill=col, width=lw)
        if pose == "arms":
            d.line([sx, sy + 8 * s, sx + sgn * 46 * s, sy - 56 * s], fill=col, width=lw)
        else:
            d.line([sx, sy + 8 * s, sx - math.sin(ang) * 52 * s, sy + 8 * s + math.cos(ang) * 52 * s], fill=col, width=lw)


def spot(im, x, top, bottom, width, alpha=70):
    """soft spotlight cone"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon([(x - 18, top), (x + 18, top), (x + width, bottom), (x - width, bottom)], fill=(255, 245, 225, alpha))
    d.ellipse([x - width, bottom - 28, x + width, bottom + 28], fill=(255, 245, 225, alpha + 25))
    layer = layer.filter(ImageFilter.GaussianBlur(22))
    im.alpha_composite(layer)


def frame_alarm(t, T):
    im = Image.new("RGBA", (W, H), (6, 6, 6, 255))
    d = ImageDraw.Draw(im)
    ring = (int(t * 8) % 2 == 0) and t < T * 0.7
    shake = (6 if ring else 0) * math.sin(t * 90)
    f = font("Montserrat-SemiBold.ttf", 210)
    txt = "05:00"
    tw = d.textlength(txt, font=f)
    # clock panel
    cx, cy = W / 2 + shake, 760
    d.rounded_rectangle([cx - 330, cy - 170, cx + 330, cy + 170], 28, outline=(90, 90, 90), width=4)
    d.text((cx - tw / 2, cy - 130), txt, font=f, fill=GOLD if ring else WHITE)
    lab = font("Montserrat-Regular.ttf", 32)
    for i, w in enumerate(("ALARM", "DAY 1")):
        tl = d.textlength(" ".join(w), font=lab)
        d.text((cx - 300 + i * (600 - tl), cy - 215), " ".join(w), font=lab, fill=GREY)
    # bed line + lying figure, wakes up and sits at 60 %
    d.line([200, 1360, 880, 1360], fill=DIM, width=5)
    if t < T * 0.6:
        figure(d, 560, 1350, 1.35, WHITE, pose="fall")
    else:
        figure(d, 540, 1356, 1.35, WHITE, pose="stand")
    if ring:
        for k in range(3):
            r = 360 + k * 40 + (t * 300) % 40
            d.arc([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], 200, 340, fill=(70, 70, 70), width=3)
    return im


def frame_walk(t, T):
    im = Image.new("RGBA", (W, H), (6, 6, 6, 255))
    d = ImageDraw.Draw(im)
    d.line([0, 1360, W, 1360], fill=DIM, width=5)
    # sleeping town: small dim figures lying
    for i, x in enumerate((120, 330, 760, 960)):
        figure(d, x, 1356, 0.55, DIM, pose="fall")
    x = 160 + ease(t / T) * 640
    figure(d, x, 1356, 1.35, WHITE, phase=t * 9, pose="walk")
    spot(im, x, 300, 1360, 150, 38)
    d = ImageDraw.Draw(im)
    day = 1 + int(ease(t / T) * 46)
    f = font("Montserrat-SemiBold.ttf", 150)
    s = f"DAY {day}"
    d.text(((W - d.textlength(s, font=f)) / 2, 520), s, font=f, fill=WHITE)
    lab = font("Montserrat-Regular.ttf", 32)
    s2 = " ".join("NO AUDIENCE")
    d.text(((W - d.textlength(s2, font=lab)) / 2, 700), s2, font=lab, fill=GREY)
    return im


def frame_stairs(t, T):
    im = Image.new("RGBA", (W, H), (6, 6, 6, 255))
    d = ImageDraw.Draw(im)
    n, sw, shh, x0, y0 = 7, 110, 70, 150, 1500
    for i in range(n):
        d.rectangle([x0 + i * sw, y0 - (i + 1) * shh, x0 + (i + 1) * sw, y0 - i * shh], outline=(110, 110, 110), width=4)
    # climbs to step 5 by 55 %, slips back to step 3 at 65 %, gets up at 85 %
    u = t / T
    if u < 0.55:
        st = ease(u / 0.55) * 5
        pose, ph = "walk", t * 10
    elif u < 0.65:
        st, pose, ph = 5 - ease((u - 0.55) / 0.1) * 2, "walk", None
    elif u < 0.85:
        st, pose, ph = 3, "fall", None
    else:
        st, pose, ph = 3, "stand", None
    k = int(st)
    fx = x0 + st * sw + sw / 2
    fy = y0 - k * shh
    figure(d, fx, fy, 0.9, WHITE, phase=ph, pose=pose)
    if 0.6 < u < 0.95:
        f = font("Montserrat-SemiBold.ttf", 120)
        d.text((fx + 60, fy - 330), "-2", font=f, fill=GOLD)
    lab = font("Montserrat-Regular.ttf", 32)
    s = " ".join("PROGRESS") + "   " + f"{int(ease(min(u, .55) / .55) * 71) if u < .6 else 43}%"
    d.text(((W - d.textlength(s, font=lab)) / 2, 520), s, font=lab, fill=GREY)
    d.rectangle([240, 580, 840, 592], outline=(90, 90, 90), width=2)
    p = (ease(min(u, .55) / .55) * 0.71) if u < .6 else 0.43
    d.rectangle([240, 580, 240 + 600 * p, 592], fill=WHITE)
    return im


def frame_summit(t, T):
    im = Image.new("RGBA", (W, H), (6, 6, 6, 255))
    d = ImageDraw.Draw(im)
    n, sw, shh, x0, y0 = 7, 110, 70, 150, 1500
    for i in range(n):
        d.rectangle([x0 + i * sw, y0 - (i + 1) * shh, x0 + (i + 1) * sw, y0 - i * shh], outline=(110, 110, 110), width=4)
    u = ease(t / (T * 0.6))
    st = 3 + u * 4
    k = min(n, int(st))
    fx = x0 + min(st, 6.5) * sw + sw / 2
    fy = y0 - k * shh
    top = u >= 1
    if top:
        spot(im, fx, 0, fy, 170, 80)
        d = ImageDraw.Draw(im)
    figure(d, fx, fy, 0.9, GOLD if top else WHITE, phase=None if top else t * 10, pose="arms" if top else "walk")
    f = font("Montserrat-SemiBold.ttf", 150)
    s = f"DAY {47 + int(u * 318)}"
    d.text(((W - d.textlength(s, font=f)) / 2, 420), s, font=f, fill=GOLD if top else WHITE)
    return im


def frame_black(t, T):
    return Image.new("RGBA", (W, H), (4, 4, 4, 255))


SCENES = {"alarm": frame_alarm, "walk": frame_walk, "stairs": frame_stairs, "summit": frame_summit, "black": frame_black}


def render(scene, secs, out):
    n = int(round(secs * FPS))
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", str(out)],
                         stdin=subprocess.PIPE)
    for i in range(n):
        im = SCENES[scene](i / FPS, secs).convert("RGB")
        if scene != "black":  # lift the composition clear of the platform caption zone (bottom ~25 %)
            c = Image.new("RGB", (W, H), (6, 6, 6))
            c.paste(im.crop((0, 200, W, H)), (0, 0))
            im = c
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    print(out, n, "frames")


if __name__ == "__main__":
    Path(sys.argv[3]).parent.mkdir(parents=True, exist_ok=True)
    render(sys.argv[1], float(sys.argv[2]), sys.argv[3])
