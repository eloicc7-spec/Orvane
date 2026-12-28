"""Re-create the local media cache after a container reset, from licenses.tsv only (no new sources).
Each Freesound page is re-read and must still show CC0 1.0; each Mixkit page must still show data-license="videoFree".
python refetch.py samples | footage <name> [<name> ...] | fonts"""
import re, sys, time, urllib.request
from pathlib import Path
P02 = Path(__file__).resolve().parents[1]
DATA = Path("/home/user/p02data")
UA = {"User-Agent": "Mozilla/5.0"}
def http(u, pause=1.2):
    time.sleep(pause)
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
rows = [l.rstrip("\n").split("\t") for l in (P02 / "licenses.tsv").read_text().splitlines()[1:] if l.strip()]
def samples():
    ok = bad = 0
    for r in rows:
        if not r[0].startswith("samples/"): continue
        f = DATA / r[0]
        if f.exists(): ok += 1; continue
        try:
            sp = http(r[1]).decode("utf8", "replace")
            if "creativecommons.org/publicdomain/zero/1.0" not in sp: print("NOT-CC0", r[1]); bad += 1; continue
            prev = re.search(r'https://cdn.freesound.org/previews/\d+/\d+_\d+-lq\.mp3', sp).group(0)
            try: data = http(prev.replace("-lq.mp3", "-hq.mp3"), 0.3)
            except Exception: data = http(prev, 0.3)
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data); ok += 1
        except Exception as e: print("ERR", r[0], type(e).__name__); bad += 1
    print("samples ok", ok, "failed", bad)
def footage(names):
    sys.path.insert(0, str(P02 / "tools")); import stock
    for n in names:
        if (DATA / "footage" / f"{n}.mp4").exists(): continue
        r = [x for x in rows if x[0] == f"footage/{n}.mp4"]
        if not r: print("unknown", n); continue
        try: stock.get(r[0][1], n, log=False); print("ok", n)
        except Exception as e: print("FAIL", n, e)
FONTS = {"CormorantGaramond.ttf": "ofl/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf", "Montserrat.ttf": "ofl/montserrat/Montserrat%5Bwght%5D.ttf",
         "Cinzel.ttf": "ofl/cinzel/Cinzel%5Bwght%5D.ttf", "BodoniModa.ttf": "ofl/bodonimoda/BodoniModa%5Bopsz%2Cwght%5D.ttf",
         "TenorSans-Regular.ttf": "ofl/tenorsans/TenorSans-Regular.ttf", "Italiana-Regular.ttf": "ofl/italiana/Italiana-Regular.ttf",
         "Anton-Regular.ttf": "ofl/anton/Anton-Regular.ttf", "Inter.ttf": "ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf"}
def fonts():
    d = DATA / "fonts"; d.mkdir(parents=True, exist_ok=True)
    for n, p in FONTS.items():
        if (d / n).exists(): continue
        try: (d / n).write_bytes(http("https://raw.githubusercontent.com/google/fonts/main/" + p, 0.2)); print("ok", n)
        except Exception as e: print("FAIL", n, e)
        lic = p.rsplit("/", 1)[0] + "/OFL.txt"
        try: (d / f"OFL_{n.split('.')[0]}.txt").write_bytes(http("https://raw.githubusercontent.com/google/fonts/main/" + lic, 0.2))
        except Exception: pass
if __name__ == "__main__":
    {"samples": lambda: samples(), "fonts": lambda: fonts(), "footage": lambda: footage(sys.argv[2:])}[sys.argv[1]]()
