"""Storyblocks usage rights of clips: EDITORIAL clips cannot be used by a brand. Read-only (public stock pages), cached.
python sb_rights.py id…  |  python sb_rights.py --file ids.txt  → prints OK / EDITORIAL / ? ; cache /home/user/p02data/v7/rights.json"""
import json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D = Path("/home/user/p02data/v7"); C = D / "rights.json"


def one(i, page):
    try: h = urllib.request.urlopen(urllib.request.Request(page, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode("utf8", "replace")
    except Exception as e: return i, None
    m = re.findall(r'"isEditorial":(true|false)', h)                       # one per page: the clip itself
    return i, ({"true": "EDITORIAL", "false": "OK"}[m[0]] if len(m) == 1 else None)


def find_page(x):
    """old clips have no id in their page address: look the title up again in the search page that found them"""
    try: h = urllib.request.urlopen(urllib.request.Request("https://www.storyblocks.com/video/search/" + urllib.parse.quote(x["q"].replace(" ", "-")), headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read().decode("utf8", "replace")
    except Exception: return None
    g = re.sub(r"[^a-z0-9]+", "-", x["name"].lower()).strip("-")[:60]
    m = set(re.findall(rf'/video/stock/{re.escape(g)}[a-z0-9-]*', h)); return "https://www.storyblocks.com" + m.pop() if len(m) == 1 else None


def rights(ids):
    db = json.loads((D / "sb.json").read_text()); c = json.loads(C.read_text()) if C.exists() else {}
    todo = [i for i in dict.fromkeys(map(str, ids)) if not c.get(i) and db.get(i, {}).get("page")]
    old = [i for i in dict.fromkeys(map(str, ids)) if not c.get(i) and i in db and not db[i].get("page")]
    with ThreadPoolExecutor(6) as ex:
        for i, u in zip(old, ex.map(lambda i: find_page(db[i]), old)):
            if u: db[i]["page"] = u; todo.append(i)
        for i, r in ex.map(lambda i: one(i, db[i]["page"]), todo): c[i] = r
    C.write_text(json.dumps(c, indent=0)); return {str(i): c.get(str(i)) for i in ids}


if __name__ == "__main__":
    a = sys.argv[1:]; ids = re.findall(r"\d{5,}", Path(a[1]).read_text()) if a[0] == "--file" else a
    r = rights(ids); g = {}
    for i, v in r.items(): g.setdefault(v or "?", []).append(i)
    for k, v in g.items(): print(k, len(v), *v)
