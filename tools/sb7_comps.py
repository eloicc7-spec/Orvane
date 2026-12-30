"""V7 comps: public watermarked previews (watermark untouched, private test). python sb7_comps.py shortlist.json [strips]
shortlist = {"A": [sheet indexes…], …}. The preview is matched to the clip's own folder+file (a page also lists header/related videos)."""
import json, re, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D = Path("/home/user/p02data/v7"); F = Path("/home/user/p02data/footage"); ST = D / "strips"; ST.mkdir(exist_ok=True)
UA = {"User-Agent": "orvane-lab/1.0 (private test)"}
db = json.loads((D / "sb.json").read_text())


def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()


def one(a):
    cat, i, x = a; out = F / f"sb_{x['id']}.mp4"; q = "cached"
    try:
        if not out.exists():
            stem = x["content"].rsplit("__", 2)[0]
            urls = [x["content"]]
            try:
                time.sleep(1)
                h = get(x["page"] or f"https://www.storyblocks.com/video/search/{x['id']}").decode("utf8", "replace").replace("\\/", "/")
                urls += re.findall(re.escape(stem) + r"__[0-9a-f]+__P\d+\.mp4", h)
            except Exception as e: q = str(e)
            u = max(set(urls), key=lambda u: int(u.rsplit("__P", 1)[1][:-4])); q = u.rsplit("__P", 1)[1][:-4]
            out.write_bytes(get(u))
        s = ST / f"{cat}_{i:03d}.jpg"
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout)
        if not s.exists():
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-threads", "1", "-skip_frame", "nokey", "-i", str(out), "-vf", f"fps={7/dur:.5f},scale=-2:150,tile=7x1", "-frames:v", "1", str(s)])
        return f"{cat}{i} {x['id']} {q} {dur:.1f}s"
    except Exception as e: return f"{cat}{i} {x['id']} FAIL {e}"


jobs = []
for cat, ids in json.load(open(sys.argv[1])).items():
    L = json.loads((D / "sheets" / f"{cat}.json").read_text()); jobs += [(cat, i, db[L[i]]) for i in ids]
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(one, jobs): print(r, flush=True)
