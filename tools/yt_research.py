"""Competitor research (read-only, public YouTube pages): search → channels → RSS (last 15 uploads with views & dates)
→ channel page (subscribers). Output research/competitors_yt.json. Stats are what YouTube shows on the fetch date."""
import json, re, sys, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"}
OUT = Path(__file__).resolve().parents[1] / "research" / "competitors_yt.json"

def get(u):
    time.sleep(1.2)
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf-8", "replace")

def init_data(html):
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S)
    return json.loads(m.group(1)) if m else {}

def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)

def search(q):
    d = init_data(get("https://www.youtube.com/results?search_query=" + urllib.parse.quote(q)))
    out = []
    for o in walk(d):
        v = o.get("videoRenderer")
        if v:
            ch = (v.get("ownerText", {}).get("runs") or [{}])[0]
            out.append({"q": q, "id": v["videoId"], "title": "".join(r["text"] for r in v["title"]["runs"]),
                        "channel": ch.get("text"), "handle": ch.get("navigationEndpoint", {}).get("browseEndpoint", {}).get("canonicalBaseUrl"),
                        "cid": ch.get("navigationEndpoint", {}).get("browseEndpoint", {}).get("browseId"),
                        "views": v.get("viewCountText", {}).get("simpleText"), "age": v.get("publishedTimeText", {}).get("simpleText"),
                        "length": v.get("lengthText", {}).get("simpleText")})
    return out

def channel(cid):
    x = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"))
    ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}
    vids = []
    for e in x.findall("a:entry", ns):
        st = e.find("m:group/m:community/m:statistics", ns)
        vids.append({"id": e.find("y:videoId", ns).text, "title": e.find("a:title", ns).text, "published": e.find("a:published", ns).text[:10],
                     "views": int(st.get("views")) if st is not None else None})
    html = get(f"https://www.youtube.com/channel/{cid}")
    subs = re.search(r'"([\d.,]+[KMB]?) subscribers"', html)
    return {"name": x.find("a:title", ns).text, "subs": subs.group(1) if subs else None, "recent": vids}

if __name__ == "__main__":
    qs = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    hits = []
    for q in qs:
        try: hits += search(q)
        except Exception as e: print("search fail", q, e)
    chans = {}
    for h in hits:
        if h["cid"]: chans.setdefault(h["cid"], []).append(h)
    ranked = sorted(chans.items(), key=lambda kv: -len(kv[1]))[:60]
    res = []
    for cid, hs in ranked:
        try: c = channel(cid)
        except Exception as e: c = {"error": str(e)}
        res.append({"cid": cid, "handle": hs[0]["handle"], "hits": len(hs), "queries": sorted({h["q"] for h in hs}), "search_hits": hs[:5], **c})
        print(len(res), hs[0]["channel"], c.get("subs"))
    OUT.write_text(json.dumps({"fetched": time.strftime("%Y-%m-%d"), "channels": res}, indent=1, ensure_ascii=False))
