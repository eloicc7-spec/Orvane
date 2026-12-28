"""ORVANE (provisional name) — premium identity v5: wordmark, monogram, avatar, lockups, palette/type sheet, end tag
(0.9 s, optional) and sonic logo (rendered with music5's own synths + Dragonfly reverb). OFL fonts only, drawn in code.
python identity5.py → /home/user/p02data/v5/identity/"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
F = Path("/home/user/p02data/fonts")
OUT = Path("/home/user/p02data/v5/identity")
OUT.mkdir(parents=True, exist_ok=True)
NOIR, IVORY, GOLD, RIVIERA, ALPINE, ASH = (11, 11, 12), (244, 239, 230), (214, 178, 106), (14, 59, 67), (247, 247, 245), (120, 116, 108)
PAL = [("Noir", NOIR), ("Ivory", IVORY), ("Champagne", GOLD), ("Riviera", RIVIERA), ("Alpine", ALPINE), ("Ash", ASH)]


def font(n, s):
    return ImageFont.truetype(str(F / n), s)


def tracked(d, xy, text, f, fill, track=0.42, anchor_center=True):
    """letter-spaced text (tracking in em); returns width"""
    widths = [d.textlength(ch, font=f) for ch in text]
    sp = f.size * track
    total = sum(widths) + sp * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill)
        x += w + sp
    return total


def monogram(size=1080, bg=NOIR, fg=IVORY, acc=GOLD, ring=True, prog=1.0):
    im = Image.new("RGB", (size, size), bg)
    d = ImageDraw.Draw(im)
    c = size / 2
    r = size * 0.30
    w = max(2, int(size * 0.012))
    if ring:
        d.ellipse([c - r, c - r, c + r, c + r], outline=fg, width=w)
    # the horizon: a fine gold line crossing the O slightly below centre, longer than the ring
    L = size * 0.42 * prog
    y = c + r * 0.12
    d.line([c - L, y, c + L, y], fill=acc, width=max(2, int(size * 0.006)))
    return im


def wordmark(w=2400, h=700, bg=NOIR, fg=IVORY, acc=GOLD, sub=True):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    f = font("BodoniModa.ttf", int(h * 0.34))
    tw = tracked(d, (w / 2, h * 0.24), "ORVANE", f, fg, 0.30)
    y = h * 0.72
    d.line([w / 2 - tw * 0.18, y, w / 2 + tw * 0.18, y], fill=acc, width=max(2, int(h * 0.006)))
    if sub:
        tracked(d, (w / 2, h * 0.79), "FILMS OF THE LIFE YOU'RE WORKING FOR", font("Montserrat-Regular.ttf", int(h * 0.045)), (170, 164, 152), 0.32)
    return im


def sheet():
    W, H = 2400, 1500
    im = Image.new("RGB", (W, H), (18, 18, 19))
    d = ImageDraw.Draw(im)
    im.paste(wordmark(1500, 440).resize((1200, 352)), (60, 60))
    im.paste(monogram(360), (1340, 60))
    im.paste(monogram(360, IVORY, NOIR, GOLD), (1740, 60))
    for i, (n, c) in enumerate(PAL):
        x = 60 + i * 380
        d.rectangle([x, 500, x + 340, 760], fill=c)
        d.text((x, 775), f"{n}  #{c[0]:02X}{c[1]:02X}{c[2]:02X}", font=font("Montserrat-Regular.ttf", 30), fill=(200, 196, 186))
    y = 880
    for txt, fn, sz, tr in (("ORVANE — display", "BodoniModa.ttf", 70, 0.08), ("AFTER HOURS — caps / chapter", "Montserrat-Regular.ttf", 40, 0.35),
                            ("first lift at nine… — lowercase serif lines", "Cormorant-Medium.ttf", 58, 0.0),
                            ("EARNED. — one-word punch (motivation only)", "Anton-Regular.ttf", 64, 0.02)):
        tracked(d, (60, y), txt, font(fn, sz), IVORY, tr, anchor_center=False)
        y += sz + 50
    d.text((60, H - 60), "ORVANE · provisional · fonts OFL (Bodoni Moda, Montserrat, Cormorant Garamond, Anton) · drawn in code",
           font=font("Montserrat-Regular.ttf", 24), fill=(120, 116, 108))
    return im


def end_tag(out_mp4, secs=0.9, fps=30):
    """optional 0.9 s end tag: horizon line draws across, wordmark fades in (for the last beat only)"""
    W, H = 1080, 1920
    n = int(secs * fps)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(out_mp4)], stdin=subprocess.PIPE)
    for i in range(n):
        u = i / (n - 1)
        im = Image.new("RGB", (W, H), NOIR)
        d = ImageDraw.Draw(im)
        L = 330 * min(1, u / 0.45) ** 0.6
        d.line([W / 2 - L, 960, W / 2 + L, 960], fill=GOLD, width=3)
        a = int(255 * max(0, min(1, (u - 0.25) / 0.35)))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        tracked(dl, (W / 2, 850), "ORVANE", font("BodoniModa.ttf", 86), IVORY + (a,), 0.30)
        im = Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()


def sonic_logo(out_wav):
    import music5 as M
    sr = M.SR
    dur = 2.4
    notes = [(n, 92, 0.0, 1.6) for n in (62, 69, 74, 78)] + [(81, 80, 0.32, 1.2)]       # D add9 with a rising top — original
    ep = M.render_part("epiano", notes, dur, 8)
    sub = M.render_part("sub", [(38, 110, 0.0, 1.0)], dur, 2)
    pad = M.render_part("pad", [(n, 60, 0.0, 1.8) for n in (50, 57, 62, 66)], dur, 8)
    x = 0.55 * ep + 0.45 * sub + 0.25 * pad
    x = x + 0.6 * M.dragonfly(M.hp_stereo(x, 300), "Hall", decay=3.0, size=40)
    x = x / (np.abs(x).max() + 1e-9) * 0.89
    sf.write(out_wav, x, sr, subtype="PCM_24")


if __name__ == "__main__":
    monogram().save(OUT / "orvane_monogram_noir.png")
    monogram(1080, IVORY, NOIR, GOLD).save(OUT / "orvane_monogram_ivory.png")
    av = monogram(1080, NOIR, IVORY, GOLD)
    m = Image.new("L", av.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, 1080, 1080], fill=255)
    av.putalpha(m)
    av.save(OUT / "orvane_avatar.png")
    wordmark().save(OUT / "orvane_wordmark_noir.png")
    wordmark(bg=IVORY, fg=NOIR).save(OUT / "orvane_wordmark_ivory.png")
    sheet().save(OUT / "orvane_identity_sheet.png")
    end_tag(OUT / "orvane_endtag.mp4")
    sonic_logo(OUT / "orvane_sonic_logo.wav")
    print("ok", sorted(p.name for p in OUT.iterdir()))
