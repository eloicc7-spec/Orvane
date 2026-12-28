"""Project 02 — real stock footage with verified commercial licence (Mixkit Video FREE License only).
Every clip page is read before download: only data-license="videoFree" is accepted (commercial use, no attribution);
"videoRestricted" (personal use only) is always rejected. Accepted clips are logged in projects/p02/licenses.tsv.
Usage: python stock.py search "<query>" [n]      → candidates with licence, sizes, orientation (read-only)
       python stock.py get <page_url> <name>     → download best size (vertical or 4K preferred) into footage/"""
import json
import re
import sys
import urllib.request
from pathlib import Path

P02 = Path(__file__).resolve().parents[1]
FOOT = Path("/home/user/p02data/footage")
LIC = P02 / "licenses.tsv"
UA = {"User-Agent": "Mozilla/5.0"}


def http(url, timeout=40, tries=4):
    """Polite: 2 s between requests, exponential back-off on HTTP 429."""
    import time
    import urllib.error
    import os
    for k in range(tries):
        time.sleep(float(os.environ.get("MIXKIT_PAUSE", "2")))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1:
                raise
            time.sleep(30 * (k + 1))


def search(query, n=12):
    slug = re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")
    html = http(f"https://mixkit.co/free-stock-video/{slug}/").decode("utf-8", "replace")
    pages = []
    for m in re.findall(r'href="(/free-stock-video/[a-z0-9-]+-(\d+)/)"', html):
        if m[0] not in [p[0] for p in pages]:
            pages.append(m)
    out = []
    for path, vid in pages[:n]:
        try:
            out.append(inspect("https://mixkit.co" + path))
        except Exception as e:
            out.append({"page": path, "error": type(e).__name__})
    return out


def inspect(page):
    html = http(page).decode("utf-8", "replace")
    vid = re.search(r"-(\d+)/?$", page).group(1)
    lic = re.findall(r'data-license="(video[A-Za-z]+)"', html)
    sizes = sorted({tuple(map(int, s.split("x"))) for s in re.findall(r"\b(\d{3,4}x\d{3,4})\b", html)
                    if int(s.split("x")[0]) >= 720 or int(s.split("x")[1]) >= 720}, key=lambda s: -s[0] * s[1])
    title = (re.search(r'og:title" content="([^"]*)', html) or [None, "?"])[1].replace(" - Free Stock Video", "")
    vertical = any(h > w for w, h in sizes)
    return {"id": vid, "page": page, "title": title, "licence": lic[0] if len(set(lic)) == 1 else lic,
            "commercial_ok": lic == ["videoFree"] or set(lic) == {"videoFree"}, "sizes": sizes[:4], "vertical": vertical}


def get(page, name, log=True):
    info = inspect(page)
    if not info["commercial_ok"]:
        raise SystemExit(f"REJECTED (licence {info['licence']}): {info['title']}")
    FOOT.mkdir(parents=True, exist_ok=True)
    html = http(page).decode("utf-8", "replace")
    m = re.search(r"https://assets\.mixkit\.co/active_storage/video_items/\d+/\d+/", html)
    urls = [(res, f"https://assets.mixkit.co/videos/{info['id']}/{info['id']}-{res}.mp4") for res in ("2160", "1080", "720")]
    if m:  # newer clips: active_storage paths (2026)
        urls = [(res, f"{m.group(0)}{info['id']}-video-{res}.mp4") for res in ("2160", "1080")] + urls + [("720", f"{m.group(0)}{info['id']}-video-720.mp4")]
    for res, url in urls:
        try:
            data = http(url, timeout=180)
        except Exception:
            continue
        if len(data) > 100_000:
            f = FOOT / f"{name}.mp4"
            f.write_bytes(data)
            if log:
              with open(LIC, "a") as fh:
                fh.write(f"footage/{f.name}\t{page}\tMixkit Video Free License (verified on page)\tyes\tno\t{info['title']} · {res}p · id {info['id']}\n")
            return {"file": str(f), "res": res, **info}
    raise SystemExit(f"no downloadable size for {page}")


if __name__ == "__main__":
    if sys.argv[1] == "search":
        for r in search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12):
            print(json.dumps(r, ensure_ascii=False))
    elif sys.argv[1] == "get":
        print(json.dumps(get(sys.argv[2], sys.argv[3]), ensure_ascii=False))
