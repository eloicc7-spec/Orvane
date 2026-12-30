"""No clip or photo of an earlier pilot (V2–V8), none shared between the V9 pilots: python check_v9.py [id…] (ids: just look them up)"""
import json, re, sys
from pathlib import Path
R = Path(__file__).parent.parent; S = Path("/home/user/p02data/v7/sheets"); sh = {}


def cid(c):
    c = c.lstrip("=").split("@")[0]
    if c.startswith("ph/"):                         # photo preview: its original video if it is a snapshot of one, else its own id
        V = Path("/home/user/p02data/v9"); i = str(json.loads((V / "I.json").read_text())[int(c[3:])]); d = json.loads((V / "img.json").read_text()).get(i, {}); return str(d.get("originalContentId") or i)
    m = re.fullmatch(r"([A-Z]+)(\d+)", c)
    if m and (S / f"{m[1]}.json").exists():
        if m[1] not in sh: sh[m[1]] = json.loads((S / f"{m[1]}.json").read_text())
        return str(sh[m[1]][int(m[2])])
    m = re.search(r"\d{5,}", c); return m[0] if m else c


def clips(p):
    d = json.loads(p.read_text()); d = d if isinstance(d, dict) else {}
    return [cid(str(s.get("clip") or s.get("src"))) for s in d.get("shots", [])]


old = {}
for v in ("v2", "v3", "v4", "v5", "v6", "v7", "v8"):
    for p in (R / "scripts" / v).glob("*.json"):
        if ".edl" not in p.name:
            for c in clips(p): old.setdefault(c, p.stem)
if __name__ == "__main__":
    if sys.argv[1:]:
        for a in sys.argv[1:]: print(a, cid(a), old.get(cid(a), "free"))
        sys.exit()
    new, bad = {}, 0
    for p in sorted((R / "scripts/v9").glob("V9_?_*.json")):
        if ".edl" in p.name: continue
        C = clips(p); print(p.stem, len(C), "shots")
        if len(set(C)) < len(C): print("  REPEATED inside", {c for c in C if C.count(c) > 1}); bad += 1
        for c in set(C):
            if c in old: print("  REUSED from", old[c], c); bad += 1
            if c in new: print("  SHARED with", new[c], c); bad += 1
            new[c] = p.stem
    print(len(old), "earlier clips;", len(new), "V9 clips;", "FAIL" if bad else "PASS"); sys.exit(bool(bad))
