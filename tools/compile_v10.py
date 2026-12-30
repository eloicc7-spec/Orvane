"""Comparative compilation of the five V10 pilots: python compile_v10.py (1.4 s title card before each; keeps own audio)."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
V = Path("/home/user/p02data/v9/renders"); FT = "/home/user/p02data/fonts/"; N = [("A", "after_midnight", "AFTER MIDNIGHT", "lujo nocturno · sin texto"), ("B", "nadie_te_lo_va_a_regalar", "NADIE TE LO VA A REGALAR", "fotografías · una frase"), ("C", "un_dia_sin_hora", "UN DÍA SIN HORA", "poder elegir · sin texto"), ("D", "disciplina", "DISCIPLINA", "animación 3D original"), ("E", "esto_no_lo_ve_nadie", "ESTO NO LO VE NADIE", "esfuerzo y recompensa")]
inp, fc = [], ""
for i, (l, f, t, e) in enumerate(N):
    im = Image.new("RGB", (1080, 1920), (11, 11, 12)); d = ImageDraw.Draw(im); d.text((540, 820), l, font=ImageFont.truetype(FT + "BodoniModa.ttf", 60), fill=(214, 178, 106), anchor="mm"); d.text((540, 950), t, font=ImageFont.truetype(FT + "BodoniModa.ttf", 62), fill=(244, 239, 230), anchor="mm"); d.text((540, 1060), e, font=ImageFont.truetype(FT + "CormorantGaramond.ttf", 56), fill=(150, 145, 136), anchor="mm"); p = V / f"card_{l}.png"; im.save(p)
    inp += ["-loop", "1", "-t", "1.4", "-i", str(p), "-f", "lavfi", "-t", "1.4", "-i", "anullsrc=r=48000:cl=stereo", "-i", str(V / f"V10_{l}_{f}.mp4")]; k = 3 * i
    fc += f"[{k}:v]fps=30,format=yuv420p,setsar=1[c{i}];[{k+2}:v]fps=30,format=yuv420p,setsar=1[v{i}];[{k+2}:a]aresample=48000[a{i}];"
fc += "".join(f"[c{i}][{3*i+1}:a][v{i}][a{i}]" for i in range(5)) + "concat=n=10:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-maxrate", "9M", "-bufsize", "14M", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(V / "V10_comparativa.mp4")], check=True)
