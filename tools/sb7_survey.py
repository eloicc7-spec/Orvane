"""V7 Storyblocks survey (read-only, public search pages; paced). query list → /home/user/p02data/v7/sb.json + thumbnails.
Usage: python sb7_survey.py queries.json   ({"cat": ["query", ...]})"""
import json, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D = Path("/home/user/p02data/v7"); (D / "th").mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "orvane-lab/1.0 (read-only research)"}
ED = re.compile(r"^[A-Z][A-Za-z .'-]+,\s*[A-Z][A-Za-z .'-]+\s*[-–—]\s*[A-Z][a-z]+ \d{1,2},? \d{4}|editorial|circa \d{4}", re.I)
F = D / "sb.json"
db = json.loads(F.read_text()) if F.exists() else {}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()


for cat, qs in json.load(open(sys.argv[1])).items():
    for q in qs:
        time.sleep(1.5)
        try:
            h = get("https://www.storyblocks.com/video/search/" + urllib.parse.quote(q.replace(" ", "-"))).decode("utf8", "replace")
        except Exception as e:
            print("fail", q, e); continue
        n = 0
        for blk in re.findall(r'\{\s*"@context": "http://schema.org",\s*"@type": "VideoObject".*?\}', h, re.S):
            g = lambda k: (re.search(rf'"{k}": "([^"]*)"', blk) or [None, None])[1]
            i = g("identifier")
            if not i or i in db: continue
            d = g("description") or ""
            m = re.search(rf'/video/stock/[a-z0-9-]+-{i}(?=["\'?])', h)
            db[i] = {"id": i, "cat": cat, "q": q, "name": g("name"), "desc": d[:200], "w": g("width"), "h": g("height"), "dur": g("duration"),
                     "ed": bool(ED.search(d + " " + (g("name") or ""))), "thumb": g("thumbnailUrl"), "content": g("contentUrl"), "page": m and "https://www.storyblocks.com" + m[0]}
            n += 1
        print(cat, "|", q, n, flush=True)
        F.write_text(json.dumps(db, indent=0))


def th(x):
    p = D / "th" / f"{x['id']}.jpg"
    if x["thumb"] and not p.exists():
        try: p.write_bytes(get(x["thumb"]))
        except Exception: pass


with ThreadPoolExecutor(4) as ex: list(ex.map(th, db.values()))
print(len(db), "clips")
