"""Three audiovisual identity directions (name NOT chosen — 'NEXORA' only as a provisional placeholder). OFL fonts only."""
from PIL import Image, ImageDraw, ImageFont
F = "/home/user/Vicecrypta-/projects/p02/fonts/"
OUT = "/home/user/Vicecrypta-/projects/p02/v2/identity/"
DIRS = [
    dict(key="I1_riviera_noir", title="I1 · RIVIERA NOIR", word="NEXORA", font="BodoniModa.ttf", sub="Montserrat.ttf",
         bg="#0B0B0C", fg="#F6F1E7", acc="#C8A96A", pal=["#0B0B0C", "#F6F1E7", "#C8A96A", "#7A1E22"],
         sig="MONACO · 43.7384° N", tag="Some summers stay with you.",
         notes=["Didone wordmark, all caps, wide tracking", "Signature: place + coordinates under the title", "Grade: bright, clean, warm highlights", "Sonic logo: filtered chord swell + sub impact", "Music: melodic house 120-124 BPM"]),
    dict(key="I2_quiet_altitude", title="I2 · QUIET ALTITUDE", word="NEXORA", font="TenorSans-Regular.ttf", sub="Montserrat.ttf",
         bg="#EEF1F3", fg="#1E2830", acc="#9C5B32", pal=["#EEF1F3", "#1E2830", "#A9C4D6", "#9C5B32"],
         sig="—— 2,738 M", tag="Last run. First toast.",
         notes=["Humanist sans, airy, lowercase-friendly", "Signature: a thin horizon line drawn under the text", "Grade: cool clean whites, warm skin", "Sonic logo: piano stab + air", "Music: après / piano house 124-126 BPM"]),
    dict(key="I3_golden_hour", title="I3 · GOLDEN HOUR CLUB", word="Nexora", font="CormorantGaramond.ttf", sub="Montserrat.ttf",
         bg="#E9D8BF", fg="#0E3B4A", acc="#C0643F", pal=["#E9D8BF", "#0E3B4A", "#C0643F", "#F7F2EA"],
         sig="Nº 04 — SUMMER", tag="No alarms. Just tides.",
         notes=["Classic serif, sentence case + italic accents", "Signature: chapter number 'Nº' top-left", "Grade: golden, saturated sea blues", "Sonic logo: marimba triad + shaker", "Music: afro / deep house 118-120 BPM"]),
]
def board(d):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), d["bg"]); dr = ImageDraw.Draw(im)
    f = lambda n, s: ImageFont.truetype(F + n, s)
    c = lambda t, y, fn, col: dr.text(((W - dr.textlength(t, font=fn)) / 2, y), t, font=fn, fill=col)
    c(d["title"], 120, f(d["sub"], 34), d["acc"])
    c(" ".join(d["word"]) if d["word"].isupper() else d["word"], 520, f(d["font"], 150 if d["word"].isupper() else 190), d["fg"])
    c("(provisional name — not decided)", 740, f(d["sub"], 26), d["acc"])
    dr.line([(390, 820), (690, 820)], fill=d["acc"], width=2)
    c(" ".join(d["sig"]), 860, f(d["sub"], 30), d["fg"])
    c(d["tag"], 1000, f(d["font"] if "Bodoni" not in d["font"] else "CormorantGaramond.ttf", 64), d["fg"])
    for i, col in enumerate(d["pal"]):
        x = 165 + i * 195; dr.rectangle([x, 1170, x + 165, 1335], fill=col, outline=d["acc"], width=2)
        dr.text((x, 1350), col, font=f(d["sub"], 24), fill=d["fg"])
    for i, n in enumerate(d["notes"]):
        dr.text((140, 1460 + i * 70), "· " + n, font=f(d["sub"], 32), fill=d["fg"])
    im.save(OUT + d["key"] + ".png"); return im
ims = [board(d) for d in DIRS]
sheet = Image.new("RGB", (3 * 540 + 40, 960 + 20), "#111")
for i, im in enumerate(ims): sheet.paste(im.resize((540, 960)), (10 + i * 550, 10))
sheet.save(OUT + "identity_directions.png")
