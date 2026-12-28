"""Project 02 — Pixabay videos (free, commercial use under the Pixabay Content License; CC0 for uploads before 9 Jan 2019).
API key: read from the PIXABAY_API_KEY environment variable only (the owner enters it in the cloud environment settings);
it is never printed, logged, stored in files or put in licenses.tsv. Rules from https://pixabay.com/api/docs/:
  · ≤100 requests / 60 s per key (we pace at ≥1.2 s and honour X-RateLimit-Remaining);
  · API responses must be cached 24 h (cache in /home/user/p02data/pixabay_cache, keyed by query);
  · no systematic mass downloads — we download only clips selected for an edit;
  · show where content comes from: every downloaded clip is logged with its Pixabay page URL and author in licenses.tsv.
Content-licence limits we enforce: no standalone redistribution; recognisable brands/people are backdrop only, never an
implied endorsement; nothing presented as a place it is not.
Usage: python pixabay.py search "<query>" [n] [--min-width 1920] [--vertical]   → candidates (read-only, cached)
       python pixabay.py get <video_id> <name>                                    → best rendition into footage/"""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

P02 = Path(__file__).resolve().parents[1]
DATA = Path("/home/user/p02data")
FOOT = DATA / "footage"
CACHE = DATA / "pixabay_cache"
LIC = P02 / "licenses.tsv"
API = "https://pixabay.com/api/videos/"
UA = {"User-Agent": "Mozilla/5.0 (P02 lab)"}
_last = [0.0]


def key():
    k = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not k:
        raise SystemExit("PIXABAY_API_KEY is not set: the owner adds it in the cloud environment settings "
                         "(Environment → Edit → environment variables) and starts a new session. Nothing was requested.")
    return k


def call(params):
    """GET the API with 24 h cache; the key is added here and never leaves this function"""
    CACHE.mkdir(parents=True, exist_ok=True)
    ck = CACHE / (hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest() + ".json")
    if ck.exists() and time.time() - ck.stat().st_mtime < 24 * 3600:
        return json.loads(ck.read_text())
    wait = 1.2 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    url = API + "?" + urllib.parse.urlencode({**params, "key": key()})
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                _last[0] = time.time()
                rem = r.headers.get("X-RateLimit-Remaining")
                data = json.loads(r.read())
                if rem is not None and int(rem) < 5:
                    time.sleep(int(r.headers.get("X-RateLimit-Reset", "30")))
                ck.write_text(json.dumps(data))
                return data
        except urllib.error.HTTPError as e:
            if e.code == 429 and k < 3:
                time.sleep(30 * (k + 1))
                continue
            # never echo the URL (it carries the key)
            raise SystemExit(f"Pixabay API error HTTP {e.code}") from None


def best(v, vertical=False):
    rs = [r for r in v["videos"].values() if r.get("url")]
    if vertical:
        rs.sort(key=lambda r: (r["height"] > r["width"], r["width"] * r["height"]), reverse=True)
    else:
        rs.sort(key=lambda r: r["width"] * r["height"], reverse=True)
    return rs[0]


def search(q, n=20, min_width=1920, vertical=False, page=1):
    d = call({"q": q, "video_type": "film", "per_page": max(3, min(200, n)), "min_width": min_width, "safesearch": "true",
              "page": page, "order": "popular"})
    out = []
    for v in d.get("hits", []):
        r = best(v, vertical)
        out.append({"id": v["id"], "page": v["pageURL"], "tags": v["tags"], "duration": v["duration"], "user": v["user"],
                    "best": f'{r["width"]}x{r["height"]}', "vertical": r["height"] > r["width"],
                    "thumb": r.get("thumbnail"), "views": v.get("views"), "downloads": v.get("downloads")})
    return out


def get(vid, name, vertical=False):
    d = call({"id": vid})
    if not d.get("hits"):
        raise SystemExit(f"no such video {vid}")
    v = d["hits"][0]
    r = best(v, vertical)
    FOOT.mkdir(parents=True, exist_ok=True)
    f = FOOT / f"{name}.mp4"
    with urllib.request.urlopen(urllib.request.Request(r["url"], headers=UA), timeout=300) as resp:
        f.write_bytes(resp.read())
    with open(LIC, "a") as fh:
        fh.write(f"footage/{f.name}\t{v['pageURL']}\tPixabay Content License (API, commercial use, no attribution required)"
                 f"\tyes\tno\t{v['tags']} · {r['width']}x{r['height']} · id {v['id']} · by {v['user']}\n")
    return {"file": str(f), "w": r["width"], "h": r["height"], "page": v["pageURL"], "user": v["user"]}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "search":
        n = int(a[2]) if len(a) > 2 and a[2].isdigit() else 20
        mw = int(a[a.index("--min-width") + 1]) if "--min-width" in a else 1920
        for r in search(a[1], n, mw, "--vertical" in a):
            print(json.dumps(r, ensure_ascii=False))
    elif a[0] == "get":
        print(json.dumps(get(int(a[1]), a[2], "--vertical" in a), ensure_ascii=False))
