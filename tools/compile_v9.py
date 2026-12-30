"""Comparative compilation of the five V9 pilots: python compile_v9.py (1.4 s title card before each; keeps own audio)."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
V = Path("/home/user/p02data/v9/renders"); FT = "/home/user/p02data/fonts/"; N = [("A", "no_risk_no_rich", "NO RISK, NO RICH", "fotografías · frase fija"), ("B", "the_life_i_want", "THE LIFE I WANT", "la vida, en movimiento"), ("C", "freedom_is_the_goal", "FREEDOM IS THE GOAL", "elegir tu tiempo"), ("D", "discipline", "DISCIPLINE", "animación 3D original"), ("E", "remember_why_you_started", "REMEMBER WHY", "esfuerzo y resultado")]
inp, fc = [], ""
for i, (l, f, t, e) in enumerate(N):
    im = Image.new("RGB", (1080, 1920), (11, 11, 12)); d = ImageDraw.Draw(im); d.text((540, 820), l, font=ImageFont.truetype(FT + "BodoniModa.ttf", 60), fill=(214, 178, 106), anchor="mm"); d.text((540, 950), t, font=ImageFont.truetype(FT + "BodoniModa.ttf", 92), fill=(244, 239, 230), anchor="mm"); d.text((540, 1060), e, font=ImageFont.truetype(FT + "CormorantGaramond.ttf", 56), fill=(150, 145, 136), anchor="mm"); p = V / f"card_{l}.png"; im.save(p)
    inp += ["-loop", "1", "-t", "1.4", "-i", str(p), "-f", "lavfi", "-t", "1.4", "-i", "anullsrc=r=48000:cl=stereo", "-i", str(V / f"V9_{l}_{f}.mp4")]; k = 3 * i
    fc += f"[{k}:v]fps=30,format=yuv420p,setsar=1[c{i}];[{k+2}:v]fps=30,format=yuv420p,setsar=1[v{i}];[{k+2}:a]aresample=48000[a{i}];"
fc += "".join(f"[c{i}][{3*i+1}:a][v{i}][a{i}]" for i in range(5)) + "concat=n=10:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-maxrate", "9M", "-bufsize", "14M", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(V / "V9_comparativa.mp4")], check=True)
