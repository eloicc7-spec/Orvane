"""Source register, shot scores and contact sheet of V9 from the EDLs: python register_v9.py
Scores: scripts/v9/scores.json {clip: [exclusividad, realismo, cine, movimiento, emoción, atención, nota?]} (1–10, by eye on the graded frame; a shot under 7.0 or with any 5 or less is replaced)."""
import json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent)); from check_v9 import cid
R = Path(__file__).parent.parent; V = Path("/home/user/p02data/v9/renders"); db = json.loads(Path("/home/user/p02data/v7/sb.json").read_text()); SC = json.loads((R / "scripts/v9/scores.json").read_text())
X = json.loads((R / "scripts/v9/extra_sources.json").read_text())                      # ids outside the survey: {id: [title, page]}
L = ["# V9 · Registro de fuentes y licencias", "", "Vistas previas públicas de Storyblocks **con su marca de agua, sin licencia**: solo prueba privada, no publicables. Ninguna descarga licenciada. Coste: 0 USD.", "«Foto» = un fotograma de la vista previa usado como fotografía fija. Sin música, sin voz y sin sonido en ningún piloto.", ""]
Q = ["# V9 · Puntuación de planos", "", "De 1 a 10, a ojo, sobre el fotograma ya encuadrado y etalonado. **Se sustituye** el plano con media inferior a 7,0 o con cualquier criterio en 5 o menos.", "En las fotografías de A y E, «Movimiento» mide el dinamismo de la composición, porque la imagen es fija.", ""]
T, low = [], []
F = ImageFont.truetype("/home/user/p02data/fonts/Montserrat.ttf", 15); F.set_variation_by_axes([600])
for p in sorted((R / "scripts/v9").glob("V9_?_*.edl.json")):
    E = json.loads(p.read_text()); l = E["id"][3]; S = [s for s in E["shots"] if not s["clip"].startswith("#")]
    L += [f"## {E['id']} — {E['duration']} s, {len(S)} planos", "", "| t | ID | Tipo | Título | Página |", "|---|---|---|---|---|"]; Q += [f"## {E['id']}", "", "| Plano | ID | Exclusividad | Realismo | Cine | Movimiento | Emoción | Atención | Media | Nota |", "|---|---|---|---|---|---|---|---|---|---|"]
    c = cv2.VideoCapture(str(V / f"{E['id']}.mp4")); want = {round((s["t0"] + s["t1"]) * 15): s for s in S}; k = 0; n = 0; M = []
    while True:
        ok, f = c.read()
        if not ok: break
        if k in want: n += 1; T.append((l, f"{l}{n}  {want[k]['t0']:.1f}s", Image.fromarray(cv2.resize(f, (216, 384), interpolation=cv2.INTER_AREA)[:, :, ::-1])))
        k += 1
    for i, s in enumerate(S):
        d = cid(s["clip"]); t, u = X.get(d) or (db[d]["name"], db[d]["page"]); v = SC[s["clip"]]; m = sum(v[:6]) / 6; M.append(m)
        if m < 7 or min(v[:6]) <= 5: low.append((l, s["clip"], v))
        L.append(f"| {s['t0']:.1f}–{s['t1']:.1f} | {d} | {'foto' if s['clip'][0] == '=' else 'vídeo'} | {t[:90].replace('|', '/')} | [Storyblocks]({u}) |"); Q.append(f"| {l}{i+1} | {d} | " + " | ".join(map(str, v[:6])) + f" | **{m:.1f}** | {v[6] if len(v) > 6 else ''} |")
    L.append(""); Q += ["", f"Media del piloto: **{sum(M)/len(M):.1f}**", ""]
L += ["## V9_D_discipline — 19 s, 7 planos", "", "Animación 3D original (`tools/shell3d.py`, Blender Cycles). Sin material de archivo. Figura humana: malla base de MakeHuman (CC0), esculpida y posada aquí.", "", "## Tipografías", "", "Bodoni Moda, Anton y Montserrat (OFL)."]
D = V / "V9_D_discipline.mp4"
if D.exists():
    c = cv2.VideoCapture(str(D)); w = [20, 43, 100, 170, 240, 310, 356, 430]; k = 0
    while True:
        ok, f = c.read()
        if not ok: break
        if k in w: T.append(("D", f"D  {k/24:.1f}s", Image.fromarray(cv2.resize(f, (216, 384), interpolation=cv2.INTER_AREA)[:, :, ::-1])))
        k += 1
(R / "research/sources_v9.md").write_text("\n".join(L) + "\n"); (R / "research/shots_v9_scores.md").write_text("\n".join(Q) + "\n"); T.sort(key=lambda a: a[0]); C = 10; h = 410; im = Image.new("RGB", (C * 222, -(-len(T) // C) * h), (11, 11, 12)); d = ImageDraw.Draw(im)
for k, (_, n, q) in enumerate(T): x, y = k % C * 222, k // C * h; im.paste(q, (x, y + 24)); d.text((x + 4, y + 3), n, font=F, fill=(214, 178, 106))
im.save(V / "V9_contact_sheet.jpg", quality=88); print(len(T), "shots; below the bar:", low or "none")
