"""CC0 one-shot samples from Freesound (public HQ previews). Licence read on EACH sound page (must link to CC0 1.0);
anything else is skipped. Logged in licenses.tsv. python samples.py <category> "<query>" [n]"""
import re, sys, time, urllib.request, urllib.parse
from pathlib import Path
P02 = Path(__file__).resolve().parents[1]
DIR = Path("/home/user/Vicecrypta-/projects/p02/samples")
UA = {"User-Agent": "Mozilla/5.0"}
def http(u):
    time.sleep(1.5)
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
def run(cat, q, n=6):
    url = "https://freesound.org/search/?" + urllib.parse.urlencode({"q": q, "f": 'license:"Creative Commons 0" duration:[0 TO 6]', "s": "Downloads desc"})
    html = http(url).decode("utf8", "replace")
    pages = list(dict.fromkeys(re.findall(r'/people/[^/"]+/sounds/(\d+)/', html)))
    got = 0
    for sid in pages:
        if got >= n: break
        f = DIR / cat / f"{sid}.mp3"
        if f.exists(): got += 1; continue
        m = re.search(rf'/people/([^/"]+)/sounds/{sid}/', html)
        page = f"https://freesound.org/people/{m.group(1)}/sounds/{sid}/"
        sp = http(page).decode("utf8", "replace")
        if "creativecommons.org/publicdomain/zero/1.0" not in sp: continue
        prev = re.search(r'https://cdn.freesound.org/previews/\d+/\d+_\d+-lq\.mp3', sp)
        if not prev: continue
        name = (re.search(r'<title>(.*?)</title>', sp, re.S) or [None, sid])[1].strip()[:70]
        f.parent.mkdir(parents=True, exist_ok=True)
        try: data = http(prev.group(0).replace("-lq.mp3", "-hq.mp3"))
        except Exception: data = http(prev.group(0))
        f.write_bytes(data); got += 1
        with open(P02 / "licenses.tsv", "a") as fh:
            fh.write(f"samples/{cat}/{sid}.mp3\t{page}\tCC0 1.0 (verified on page)\tyes\tno\tFreesound HQ preview · {name}\n")
    print(cat, q, got)
if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6)
