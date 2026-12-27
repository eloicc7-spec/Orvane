"""Three premium identity directions (v3): logo mark (code-drawn), wordmark, palette, bios, handle check, and a 1.2 s
audiovisual signature (end tag: mark animation + sonic logo synthesised by us). OFL fonts only. No name is final."""
import math
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

F = "/home/user/Vicecrypta-/projects/p02/fonts/"
OUT = Path("/home/user/Vicecrypta-/projects/p02/v3/identity/")
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000

DIRS = [
    dict(key="D1_ORVANE", name="ORVANE", style="Riviera Noir", font="BodoniModa.ttf", bg=(11, 11, 12), fg=(246, 241, 231), acc=(200, 169, 106),
         pal=["#0B0B0C", "#F6F1E7", "#C8A96A", "#1F3A4D"], mark="horizon",
         handles="@orvane.world (TikTok: no profile found · YouTube: free)",
         bio_ig="Riviera summers, fast cars, slow evenings.\nFilmed for the ones who go.", bio_tt="Riviera summers. Fast cars. Slow evenings.",
         bio_yt="ORVANE is a luxury lifestyle film label: the Riviera, the Alps and the open road in under 30 seconds. Original music, no narration.",
         sig="Horizon line cuts the O + chord swell, sub drop", tag="Summer, unhurried."),
    dict(key="D2_HAUTVAL", name="HAUTVAL", style="Quiet Altitude", font="TenorSans-Regular.ttf", bg=(238, 241, 243), fg=(30, 40, 48), acc=(156, 91, 50),
         pal=["#EEF1F3", "#1E2830", "#A9C4D6", "#9C5B32"], mark="peak",
         handles="@hautvalclub (TikTok: no profile found · YouTube: free)",
         bio_ig="Above the clouds, below the radar.\nAlpine days, après nights.", bio_tt="Alpine days. Après nights. Above the clouds.",
         bio_yt="HAUTVAL films the high life at altitude and by the sea: ski, après, supercars and summer coasts. Original music, no narration.",
         sig="A fine line climbs into a peak + piano stab with air", tag="Last run. First toast."),
    dict(key="D3_AZURELLE", name="Azurelle", style="Golden Mediterranean", font="CormorantGaramond.ttf", bg=(233, 216, 191), fg=(14, 59, 74), acc=(192, 100, 63),
         pal=["#E9D8BF", "#0E3B4A", "#C0643F", "#F7F2EA"], mark="sun",
         handles="@azurellelife (TikTok: no profile found · YouTube: free)",
         bio_ig="Salt, sun and somewhere new.\nThe Mediterranean, slowly.", bio_tt="Salt, sun and somewhere new.",
         bio_yt="Azurelle is the golden hour of the Mediterranean: boats, villas, coastlines and the people who live there. Original music, no narration.",
         sig="Half sun sinks into the waves + marimba triad", tag="No alarms. Just tides."),
]


def mark(dr, kind, cx, cy, r, col, w, prog=1.0):
    """draw the logo mark; prog 0..1 animates it"""
    if kind == "horizon":
        a = 360 * min(1, prog * 1.4)
        dr.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + a, fill=col, width=w)
        lp = max(0, (prog - 0.35) / 0.65)
        L = r * 1.6 * lp
        dr.line([(cx - L, cy + r * 0.18), (cx + L, cy + r * 0.18)], fill=col, width=max(2, w // 2))
    elif kind == "peak":
        p = min(1, prog * 1.2)
        pts = [(cx - r, cy + r * 0.5), (cx, cy - r * 0.6), (cx + r, cy + r * 0.5)]
        if p < 0.5:
            t = p / 0.5
            dr.line([pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * t, pts[0][1] + (pts[1][1] - pts[0][1]) * t)], fill=col, width=w)
        else:
            t = (p - 0.5) / 0.5
            dr.line([pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * t, pts[1][1] + (pts[2][1] - pts[1][1]) * t)], fill=col, width=w, joint="curve")
        dr.line([(cx - r * 0.35, cy + r * 0.5 + w * 2), (cx + r * 0.35, cy + r * 0.5 + w * 2)], fill=col, width=max(2, w // 2))
    elif kind == "sun":
        s = cy + r * 0.25 + (1 - min(1, prog * 1.3)) * r * 0.6
        dr.pieslice([cx - r * 0.7, s - r * 0.7, cx + r * 0.7, s + r * 0.7], 180, 360, fill=col)
        for i in range(3):
            y = cy + r * 0.38 + i * r * 0.22
            L = r * (1.0 - i * 0.22) * min(1, max(0, prog * 1.5 - 0.2 * i))
            dr.line([(cx - L, y), (cx + L, y)], fill=col, width=max(2, w // 2))


def sonic(kind, dur=1.2):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 2.2)
    if kind == "horizon":
        x = sum(np.sin(2 * np.pi * f * t) for f in (220, 261.6, 329.6, 440)) / 4 * (1 - np.exp(-t * 6)) * env
        x += np.sin(2 * np.pi * np.cumsum(45 + 40 * np.exp(-t * 9)) / SR) * np.exp(-t * 4) * 0.8
    elif kind == "peak":
        x = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2 + k)) / k for f in (293.7, 370, 440) for k in (1, 2, 3)) / 3
        x += np.random.default_rng(1).standard_normal(len(t)) * 0.02 * np.exp(-t * 3)
    else:
        x = np.zeros(len(t))
        for i, f in enumerate((392, 493.9, 587.3)):
            k = int(i * 0.12 * SR)
            tt = t[: len(t) - k]
            x[k:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 7) + 0.3 * np.sin(2 * np.pi * f * 3.9 * tt) * np.exp(-tt * 25)
    fade = int(0.15 * SR)
    x[-fade:] *= np.linspace(1, 0, fade)
    return np.stack([x, x], 1) / (np.abs(x).max() + 1e-9) * 0.8


def board(d):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), d["bg"])
    dr = ImageDraw.Draw(im)
    f = lambda n, s: ImageFont.truetype(F + n, s)  # noqa: E731
    c = lambda t, y, fn, col: dr.text(((W - dr.textlength(t, font=fn)) / 2, y), t, font=fn, fill=col)  # noqa: E731
    c(f"{d['key'][:2]} · {d['style'].upper()}", 90, f("Montserrat.ttf", 32), d["acc"])
    mark(dr, d["mark"], W // 2, 360, 120, d["fg"], 6)
    wm = " ".join(d["name"]) if d["name"].isupper() else d["name"]
    c(wm, 560, f(d["font"], 120 if d["name"].isupper() else 150), d["fg"])
    c("candidate name — not decided · trademark not checked", 730, f("Montserrat.ttf", 24), d["acc"])
    c(d["tag"], 810, f("CormorantGaramond.ttf", 60), d["fg"])
    for i, col in enumerate(d["pal"]):
        x = 165 + i * 195
        dr.rectangle([x, 930, x + 165, 1060], fill=col, outline=d["acc"], width=2)
        dr.text((x, 1068), col, font=f("Montserrat.ttf", 22), fill=d["fg"])
    y = 1140
    for lab, txt in (("Instagram", d["bio_ig"]), ("TikTok", d["bio_tt"]), ("Signature", d["sig"]), ("Handle", d["handles"])):
        dr.text((110, y), lab.upper(), font=f("Montserrat.ttf", 24), fill=d["acc"])
        y += 34
        for line in txt.split("\n"):
            dr.text((110, y), line, font=f("Montserrat.ttf", 30), fill=d["fg"])
            y += 42
        y += 22
    im.save(OUT / f"{d['key']}_board.png")
    logo = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
    mark(ImageDraw.Draw(logo), d["mark"], 400, 400, 260, d["fg"] + (255,), 12)
    logo.save(OUT / f"{d['key']}_mark.png")
    return im


def endtag(d):
    """1.2 s signature for the END of a film (never before the hook); text-free version usable as a loop tail"""
    fr = OUT / f"{d['key']}_frames"
    fr.mkdir(exist_ok=True)
    n = 36
    for i in range(n):
        p = min(1, i / (n * 0.7))
        im = Image.new("RGB", (1080, 1920), d["bg"])
        dr = ImageDraw.Draw(im)
        mark(dr, d["mark"], 540, 860, 130, d["fg"], 6, p)
        if i > n * 0.45:
            a = min(1, (i - n * 0.45) / (n * 0.3))
            col = tuple(int(d["bg"][k] + (d["fg"][k] - d["bg"][k]) * a) for k in range(3))
            fn = ImageFont.truetype(F + d["font"], 84 if d["name"].isupper() else 110)
            wm = " ".join(d["name"]) if d["name"].isupper() else d["name"]
            dr.text(((1080 - dr.textlength(wm, font=fn)) / 2, 1060), wm, font=fn, fill=col)
        im.save(fr / f"{i:03d}.png")
    wav = OUT / f"{d['key']}_sonic.wav"
    sf.write(wav, sonic(d["mark"]), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", str(fr / "%03d.png"), "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", "-c:a", "aac", "-shortest", str(OUT / f"{d['key']}_signature.mp4")], check=True)


ims = [board(d) for d in DIRS]
for d in DIRS:
    endtag(d)
sheet = Image.new("RGB", (3 * 540 + 40, 980), "#111")
for i, im in enumerate(ims):
    sheet.paste(im.resize((540, 960)), (10 + i * 550, 10))
sheet.save(OUT / "identity_v3_directions.png")
print("ok")
