"""Source & licence register + shot contact sheet from the V8 EDLs: python register_v8.py"""
import json, subprocess
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).parent.parent; V = Path("/home/user/p02data/v8/renders"); db = json.loads(Path("/home/user/p02data/v7/sb.json").read_text()); L = ["# V8 — registro de fuentes y licencias", "", "Vídeo de archivo: vistas previas públicas de Storyblocks **con marca de agua, sin licencia**: solo prueba privada, no publicables. Ninguna descarga licenciada. Coste: 0 USD.", "Pixabay: sin clave en este entorno. Mixkit: devolvió límite de peticiones (429). No se usaron.", ""]; T = []
F = ImageFont.truetype("/home/user/p02data/fonts/Montserrat.ttf", 15); F.set_variation_by_axes([600])
def fr(p, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(p), "-frames:v", "1", "-vf", "scale=216:-1", "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "3", "-"], capture_output=True).stdout; return Image.fromarray(cv2.imdecode(np.frombuffer(b, np.uint8), 1)[:, :, ::-1])
for p in sorted((R / "scripts/v8").glob("V8_?_*.edl.json")):
    E = json.loads(p.read_text()); L += [f"## {E['id']} — {E['duration']} s, {len(E['shots'])} planos", "", "| t | ID | Título | Página |", "|---|---|---|---|"]
    for i, s in enumerate(E["shots"]):
        x = db[s["id"]]; L.append(f"| {s['t0']:.1f}–{s['t1']:.1f} | {s['id']} | {x['name'][:90].replace('|', '/')} | [Storyblocks]({x['page']}) |"); T.append((E["id"][3:4], f"{E['id'][3]}{i+1}  {s['t0']:.1f}s", V / f"{E['id']}.mp4", (s["t0"] + s["t1"]) / 2))
    L.append("")
D = V / "V8_D_discipline.mp4"
L += ["## V8_D_discipline — 18 s, 5 planos", "", "Animación 3D original (`tools/path3d.py`, Blender Cycles). Sin material de terceros.", ""]
if D.exists():
    for i, t in enumerate((1.6, 5, 8.6, 11.4, 16.6)): T.append(("D", f"D{i+1}", D, t))
L += ["## Sonido", "", "| Uso | Fuente | Licencia |", "|---|---|---|", "| E | Locución sintética, Supertonic 3 (voz 7). Guion propio | ver `research/tools_v8.md`; debe avisarse |", "| C, D | [Freesound 517945](https://freesound.org/s/517945/) y [610325](https://freesound.org/s/610325/), jackmichaelking | CC0 |", "| C, F | [Freesound 376796](https://freesound.org/s/376796/), amholma | CC0 |", "| C | [Freesound 864103](https://freesound.org/s/864103/), SilverIllusionist | CC0 |", "| C, D, F | Viento: ruido filtrado propio | propio |", "", "Sin música en ningún piloto.", "", "## Tipografías", "", "Bodoni Moda, Anton, Cormorant Garamond y Montserrat (OFL)."]
(R / "research/sources_v8.md").write_text("\n".join(L) + "\n"); T.sort(key=lambda a: a[0]); C = 10; h = 384 + 26; im = Image.new("RGB", (C * 222, -(-len(T) // C) * h), (11, 11, 12)); d = ImageDraw.Draw(im)
for k, (_, n, p, t) in enumerate(T): x, y = k % C * 222, k // C * h; im.paste(fr(p, t), (x, y + 24)); d.text((x + 4, y + 3), n, font=F, fill=(214, 178, 106))
im.save(V / "V8_contact_sheet.jpg", quality=88); print(len(T), "shots")
