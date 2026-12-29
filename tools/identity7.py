"""ORVANE V7: identity board + pilot comparison (sheet and synced side-by-side video). python identity7.py [board|sheet|video]…
Reads v7/renders/*.mp4 and docs/v7_scores.json. Drawn in code, OFL fonts only."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = Path("/home/user/p02data"); R = D / "v7/renders"; F = D / "fonts"; O = D / "v7/out"; O.mkdir(exist_ok=True)
NOIR, IVORY, GOLD, RIV, ALP, ASH = (11, 11, 12), (244, 239, 230), (214, 178, 106), (14, 59, 67), (247, 247, 245), (120, 116, 108)
IDS = ["V7_A_after_dark", "V7_B_the_life", "V7_C_quiet_wealth", "V7_D_no_risk", "V7_E_built"]; SC = json.loads((Path(__file__).parent.parent / "docs/v7_scores.json").read_text())


def ft(n, s, w=None):
    f = ImageFont.truetype(str(F / n), s)
    if w: f.set_variation_by_axes([w])
    return f


BOD = lambda s: ft("BodoniModa.ttf", s)
MON = lambda s, w=400: ft("Montserrat.ttf", s, w)


def tr(d, x, y, t, f, fill, k=.3, c=False):
    ws = [d.textlength(a, font=f) for a in t]; W = sum(ws) + f.size * k * (len(t) - 1); x = x - W / 2 if c else x
    for a, w in zip(t, ws): d.text((x, y), a, font=f, fill=fill); x += w + f.size * k
    return W


def wrap(d, x, y, t, f, fill, w, lh=1.45):
    line = ""
    for p in t.split():
        if d.textlength(line + " " + p, font=f) > w: d.text((x, y), line, font=f, fill=fill); y += f.size * lh; line = p
        else: line = (line + " " + p).strip()
    d.text((x, y), line, font=f, fill=fill); return y + f.size * lh


def still(v, t, size):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(R / f"{v}.mp4"), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    import io; return Image.open(io.BytesIO(r)).convert("RGB").resize(size, Image.LANCZOS)


def symbol(s, bg, fg, sphere=False):
    q = 4; im = Image.new("RGB", (s * q, s * q), bg); d = ImageDraw.Draw(im); c = s * q / 2; r = s * q * .27; y = c + r * .12; L = s * q * .4
    if sphere:
        for i in range(60, 0, -1): u = i / 60; g = 1 - u; d.ellipse([c - r * u - r * .28 * g, c - r * u - r * .32 * g, c + r * u - r * .28 * g, c + r * u - r * .32 * g], fill=tuple(int(a + (b - a) * g ** 1.3) for a, b in zip((96, 66, 24), (255, 236, 190))))
    else: d.ellipse([c - r, c - r, c + r, c + r], outline=fg, width=int(s * q * .012))
    d.line([c - L, y, c + L, y], fill=GOLD, width=max(4, int(s * q * .007))); return im.resize((s, s), Image.LANCZOS)


def board():
    W, H, M = 2400, 3560, 110; im = Image.new("RGB", (W, H), NOIR); d = ImageDraw.Draw(im); y = 120; g = (176, 170, 158)
    tw = tr(d, W / 2, y, "ORVANE", BOD(190), IVORY, .3, True); d.line([W / 2 - tw * .18, y + 300, W / 2 + tw * .18, y + 300], fill=GOLD, width=4)
    tr(d, W / 2, y + 350, "IDENTIDAD VISUAL V7 · PROPUESTA DEFINITIVA", MON(30, 500), g, .3, True); y = 620
    def head(t, y): tr(d, M, y, t, MON(26, 600), GOLD, .3); d.line([M, y + 52, W - M, y + 52], fill=(52, 50, 46), width=2); return y + 90
    y = head("EL SÍMBOLO: EL HORIZONTE", y); s = 400
    for i, (a, b, sp) in enumerate([(NOIR, IVORY, False), (IVORY, NOIR, False), (RIV, IVORY, False), (NOIR, IVORY, True)]):
        x = M + i * (s + 30); im.paste(symbol(s, a, b, sp), (x, y)); d.rectangle([x, y, x + s, y + s], outline=(52, 50, 46))
    x = M + 4 * (s + 30) + 10; wrap(d, x, y, "La O de ORVANE cruzada por una línea dorada: donde estás y hasta dónde llegas. En 3D es la esfera de oro que recorre NO RISK. NO REWARD. y termina siendo su punto final. Sirve de avatar, de marca de agua y de objeto.", MON(27), g, W - M - x); y += s + 100
    y = head("COLOR", y); cw = (W - 2 * M) // 6
    for i, (n, c, u) in enumerate([("Noir", NOIR, "Fondo"), ("Ivory", IVORY, "Texto"), ("Champagne", GOLD, "Solo líneas y oro"), ("Riviera", RIV, "Acento de día"), ("Alpine", ALP, "Fondo claro"), ("Ash", ASH, "Secundario")]):
        x = M + i * cw; d.rectangle([x, y, x + cw - 20, y + 190], fill=c, outline=(52, 50, 46)); d.text((x, y + 208), n, font=MON(30, 600), fill=IVORY); d.text((x, y + 250), "#%02X%02X%02X" % c, font=MON(25), fill=g); d.text((x, y + 286), u, font=MON(25), fill=g)
    y += 400; y = head("TIPOGRAFÍA", y); cols = [("Bodoni Moda", "Marca y frase memorable", "Se construye.", BOD(96)), ("Anton", "Impacto y 3D", "NO RISK.", ft("Anton-Regular.ttf", 110)), ("Montserrat 500", "Rótulos, muy espaciados", "O R V A N E", MON(62, 500))]
    for i, (n, u, t, f) in enumerate(cols):
        x = M + i * 740; d.text((x, y + 130), t, font=f, fill=IVORY, anchor="ls"); d.text((x, y + 165), n, font=MON(28, 600), fill=GOLD); d.text((x, y + 205), u, font=MON(25), fill=g)
    y += 320; y = head("CINCO REGISTROS, UNA MARCA", y); w = 412; h = int(w * 16 / 9)
    for i, v in enumerate(IDS):
        x = M + i * (w + 30); c = SC[v]; im.paste(still(v, c["still"], (w, h)), (x, y)); d.text((x, y + h + 18), c["name"], font=MON(30, 600), fill=IVORY); wrap(d, x, y + h + 62, c["register"], MON(23), g, w)
    y += h + 270; y = head("REGLAS FIJAS", y)
    rules = ["La firma aparece solo en los últimos segundos: ORVANE a 34 px con su línea dorada, sobre la imagen. Nunca hay cartela final ni intro con logo.", "El primer fotograma siempre es acción o revelación.", "El movimiento viene de la toma. No se añade zoom digital.",
             "Máximo una frase por vídeo. Si la imagen se entiende sola, no lleva texto.", "Ningún clip se repite entre vídeos de una misma tanda.", "Cada registro tiene su propio ritmo y etalonaje. La firma, el dorado y el corte final en bucle son lo común."]
    for i, t in enumerate(rules):
        x = M + (i % 3) * 740; yy = y + (i // 3) * 220; d.text((x, yy), str(i + 1), font=BOD(54), fill=GOLD); wrap(d, x + 60, yy + 14, t, MON(26), IVORY, 620)
    y += 480; print("board height used", y); im.crop((0, 0, W, y)).save(O / "ORVANE_V7_identidad.png")


def sheet():
    K = ["Impacto inicial", "Exclusividad visual", "Variedad", "Movimiento", "Calidad cinematográfica", "Emoción", "Identidad de marca"]; W, M, w = 2400, 90, 420; h = int(w * 16 / 9); im = Image.new("RGB", (W, 2600), NOIR); d = ImageDraw.Draw(im); g = (176, 170, 158)
    tr(d, M, 80, "ORVANE V7 · COMPARATIVA DE PILOTOS", MON(36, 600), IVORY, .2); y = 180
    for i, v in enumerate(IDS):
        x = M + i * (w + 30); c = SC[v]; im.paste(still(v, .03, (w, h)), (x, y)); d.text((x, y + h + 20), c["name"], font=MON(32, 600), fill=IVORY); d.text((x, y + h + 64), c["meta"], font=MON(24), fill=g); yy = y + h + 120
        for k, n in zip(K, c["scores"]):
            d.text((x, yy), k, font=MON(24), fill=g); d.text((x + w, yy), str(n), font=MON(26, 600), fill=IVORY, anchor="ra"); d.rectangle([x, yy + 38, x + w, yy + 42], fill=(46, 45, 42)); d.rectangle([x, yy + 38, x + int(w * n / 10), yy + 42], fill=GOLD); yy += 66
        d.text((x, yy + 6), "Media", font=MON(28, 600), fill=IVORY); d.text((x + w, yy + 2), f"{sum(c['scores'])/7:.1f}".replace(".", ","), font=MON(34, 600), fill=GOLD, anchor="ra"); e = wrap(d, x, yy + 66, c["why"], MON(23), g, w)
    im.crop((0, 0, W, int(yy + 66 + 23 * 1.45 * 12))).save(O / "ORVANE_V7_comparativa.png")


def video():
    w, h = 432, 768; n = len(IDS); inp = sum([["-stream_loop", "-1", "-i", str(R / f"{v}.mp4")] for v in IDS], [])
    fc = ";".join(f"[{i}:v]scale={w}:{h},setsar=1[a{i}]" for i in range(n)) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"hstack=inputs={n}[o]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", fc, "-map", "[o]", "-t", "20", "-r", "30", "-c:v", "libx264", "-crf", "21", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(O / "ORVANE_V7_comparativa.mp4")], check=True)


for a in sys.argv[1:] or ["board", "sheet", "video"]: globals()[a]()
