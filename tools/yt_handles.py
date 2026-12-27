"""Verify named YouTube accounts: subs (channel page), last-15 uploads with views/dates (RSS), whether the top recent
upload is a Short (youtube.com/shorts/<id> answers 200 without redirect). Appends to research/competitors_named.json."""
import json, re, sys, time, urllib.request, statistics as st, xml.etree.ElementTree as ET
from pathlib import Path
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"}
OUT = Path(__file__).resolve().parents[1] / "research" / "competitors_named.json"
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
op = urllib.request.build_opener(NoRedir)
def get(u):
    time.sleep(1); return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf8", "replace")
def is_short(v):
    try: return op.open(urllib.request.Request(f"https://www.youtube.com/shorts/{v}", headers=UA), timeout=20).status == 200
    except Exception: return False
res = json.loads(OUT.read_text()) if OUT.exists() else {}
for line in open(sys.argv[1]):
    if not line.strip() or line.startswith("#"): continue
    handle, theme = [x.strip() for x in line.split("|")]
    if handle in res: continue
    try:
        h = get(f"https://www.youtube.com/{handle}")
        cid = re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', h).group(1)
        subs = (re.search(r'([\d.,]+[KMB]?) subscribers', h) or [None, None])[1]
        x = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"))
        ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}
        vids = [{"id": e.find("y:videoId", ns).text, "title": e.find("a:title", ns).text, "published": e.find("a:published", ns).text[:10],
                 "views": int(e.find("m:group/m:community/m:statistics", ns).get("views"))} for e in x.findall("a:entry", ns)]
        top = sorted(vids, key=lambda v: -v["views"])[:3]
        for t in top: t["short"] = is_short(t["id"])
        res[handle] = {"theme": theme, "cid": cid, "subs": subs, "n_recent": len(vids), "median_recent": int(st.median([v["views"] for v in vids])) if vids else None,
                       "top3_recent": top, "url": f"https://www.youtube.com/{handle}", "fetched": time.strftime("%Y-%m-%d")}
        print(handle, subs, res[handle]["median_recent"], [(t["views"], t["short"]) for t in top])
    except Exception as e:
        res[handle] = {"theme": theme, "error": str(e)[:80]}; print(handle, "ERR", str(e)[:60])
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
