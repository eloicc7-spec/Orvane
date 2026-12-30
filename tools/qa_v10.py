"""QA of the V10 masters: python qa_v10.py — size/SAR/fps/duration/audio level, black runs, frozen runs, cuts on the beat grid, repeated clips."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).parent.parent; V = Path("/home/user/p02data/v9/renders"); sh = lambda *a: subprocess.run(a, capture_output=True, text=True, stdin=subprocess.DEVNULL)


def one(p):
    j = json.loads(sh("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,sample_aspect_ratio,r_frame_rate,pix_fmt:format=duration,size", "-of", "json", str(p)).stdout); v = [s for s in j["streams"] if s["codec_type"] == "video"][0]; a = [s for s in j["streams"] if s["codec_type"] == "audio"]
    e = sh("ffmpeg", "-threads", "2", "-i", str(p), "-vf", "blackdetect=d=0.1:pix_th=0.06:pic_th=0.985,scale=270:-2,freezedetect=n=0.0005:d=0.7", "-af", "volumedetect", "-f", "null", "-").stderr if a else ""
    ok = (v["width"], v["height"], v["sample_aspect_ratio"], v["pix_fmt"]) == (1080, 1920, "1:1", "yuv420p"); q = f"{p.stem}: {float(j['format']['duration']):.2f}s {v['r_frame_rate']} {int(j['format']['size'])/1e6:.1f}MB size/SAR {'OK' if ok else 'BAD'} | audio {re.findall('max_volume: (.*)', e) or 'none'} | black {re.findall('black_start:([0-9.]+) black_end:([0-9.]+)', e)} | frozen {re.findall('freeze_start: ([0-9.]+)', e)}"
    d = R / "scripts/v10" / f"{p.stem}.edl.json"
    if d.exists():
        E = json.loads(d.read_text()); b = 60 / E["bpm"]; off = max(abs(s["t0"] / b * 4 - round(s["t0"] / b * 4)) * b / 4 for s in E["shots"]); q += f" | {len(E['shots'])} shots, worst cut {off*1000:.0f} ms off the ¼-beat grid"
    return q


with ThreadPoolExecutor(3) as ex: print(*ex.map(one, sorted(V.glob("V10_?_*.mp4"))), sep="\n")
print(sh(sys.executable, str(R / "scripts/v10/mk10.py")).stdout.strip())      # repeats, earlier use and editorial rights
