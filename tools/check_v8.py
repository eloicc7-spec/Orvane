"""No clip of an earlier pilot, none shared between the V8 pilots: python check_v8.py"""
import json, re, sys
from pathlib import Path
R = Path(__file__).parent.parent; S = Path("/home/user/p02data/v7/sheets"); sh = {}


def cid(c):
    m = re.search(r"\d{5,}", c)
    if m: return m[0]
    if re.fullmatch(r"[A-Z]\d+", c): sh.setdefault(c[0], json.loads((S / f"{c[0]}.json").read_text())); return str(sh[c[0]][int(c[1:])])
    return c


def clips(p):
    d = json.loads(p.read_text()); d = d if isinstance(d, dict) else {}
    return {cid(str(s.get("clip") or s.get("src"))) for s in d.get("shots", [])}


old = {}
for v in ("v2", "v3", "v4", "v5", "v6", "v7"):
    for p in (R / "scripts" / v).glob("*.json"):
        if ".edl" not in p.name:
            for c in clips(p): old.setdefault(c, p.stem)
new, bad = {}, 0
for p in sorted((R / "scripts/v8").glob("V8_?_*.json")):
    if ".edl" in p.name: continue
    C = clips(p); print(p.stem, len(C), "clips")
    for c in C:
        if c in old: print("  REUSED from", old[c], c); bad += 1
        if c in new: print("  SHARED with", new[c], c); bad += 1
        new[c] = p.stem
print(len(old), "earlier clips;", len(new), "V8 clips;", "FAIL" if bad else "PASS"); sys.exit(bool(bad))
