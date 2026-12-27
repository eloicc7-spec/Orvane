"""Shorts vs long-form per channel (public pages only, no video download).
Shorts tab → ~48 recent Shorts with views; median; outliers (views / median); /shorts/<id> page → exact views, date, likes,
sound attribution. RSS → recent uploads; those not in the Shorts list are long-form. Out: research/shorts_vs_long.json"""
import json, re, sys, time, statistics as st, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"}
OUT = Path(__file__).resolve().parents[1] / "research" / "shorts_vs_long.json"
def get(u):
    time.sleep(1.2)
    s = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode("utf8", "replace")
    return s.replace("\\x22", '"').replace("\\x7b", "{").replace("\\x7d", "}").replace("\\x5b", "[").replace("\\x5d", "]")
def num(t):
    t = t.replace(",", "").lower(); m = re.match(r"([\d.]+)\s*(thousand|million|billion|k|m|b)?", t)
    if not m: return None
    return int(float(m.group(1)) * {"thousand": 1e3, "k": 1e3, "million": 1e6, "m": 1e6, "billion": 1e9, "b": 1e9}.get(m.group(2), 1))
def shorts_tab(h):
    s = get(f"https://www.youtube.com/{h}/shorts")
    out, seen = [], set()
    for b in s.split('"shortsLockupViewModel"')[1:]:
        e = re.search(r'"entityId":"shorts-shelf-item-([\w-]{11})"', b)
        a = re.search(r'"accessibilityText":"(.*?), ([\d.,]+ ?(?:thousand|million|billion)?) views - play Short"', b)
        if e and a and e.group(1) not in seen:
            seen.add(e.group(1)); out.append({"id": e.group(1), "title": a.group(1), "views": num(a.group(2))})
    return out
def short_page(vid):
    s = get(f"https://www.youtube.com/shorts/{vid}")
    v = re.search(r'"views":\{"simpleText":"([\d,]+) views"\}', s); d = re.search(r'"publishDate":\{"simpleText":"([^"]+)"\}', s)
    l = re.search(r'"label":\{"simpleText":"Likes"\},"accessibilityText":"([^"]+)"', s)
    snd = re.search(r'"soundAttributionTitle":\{"content":"([^"]+)"', s)
    ttl = re.search(r'"reelPlayerHeaderRenderer".{0,3000}?"reelTitleText":\{"runs":\[\{"text":"([^"]+)"', s) or re.search(r'<meta name="title" content="([^"]+)"', s)
    return {"views_exact": int(v.group(1).replace(",", "")) if v else None, "date": d.group(1) if d else None,
            "likes": l.group(1) if l else None, "sound": snd.group(1) if snd else None, "page_title": ttl.group(1) if ttl else None}
def rss(h):
    s = get(f"https://www.youtube.com/{h}")
    cid = re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', s).group(1)
    subs = (re.search(r'([\d.,]+[KMB]) subscribers', s) or [None, None])[1]
    x = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"))
    ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}
    return subs, [{"id": e.find("y:videoId", ns).text, "title": e.find("a:title", ns).text, "date": e.find("a:published", ns).text[:10],
                   "views": int(e.find("m:group/m:community/m:statistics", ns).get("views"))} for e in x.findall("a:entry", ns)]
res = json.loads(OUT.read_text()) if OUT.exists() else {}
for line in open(sys.argv[1]):
    if not line.strip() or line.startswith("#"): continue
    h, theme = [x.strip() for x in line.split("|")]
    if h in res: continue
    try:
        sh = shorts_tab(h); subs, up = rss(h)
        ids = {x["id"] for x in sh}
        longs = [u for u in up if u["id"] not in ids]
        med = st.median([x["views"] for x in sh if x["views"]]) if sh else None
        top = sorted([x for x in sh if x["views"]], key=lambda x: -x["views"])[:3]
        rmap = {u["id"]: u for u in up}
        for t in top:
            t["x_median"] = round(t["views"] / med, 1) if med else None
            if t["id"] in rmap:  # exact views + date from the channel RSS (same video id, reliable)
                t["views_exact"], t["date"] = rmap[t["id"]]["views"], rmap[t["id"]]["date"]
            else:
                t["views_exact"], t["date"] = None, "older than the last 15 uploads"
        recent_sh = [dict(u, short=True) for u in up if u["id"] in ids][:3]
        res[h] = {"theme": theme, "url": f"https://www.youtube.com/{h}", "subs": subs, "n_shorts_seen": len(sh), "shorts_median_views": med,
                  "top_shorts": top, "recent_shorts_rss": recent_sh, "recent_long": longs[:5], "long_median_views": st.median([u["views"] for u in longs]) if longs else None,
                  "fetched": time.strftime("%Y-%m-%d")}
        print(h, subs, len(sh), med, [(t["views"], t.get("date"), t.get("x_median")) for t in top])
    except Exception as e:
        res[h] = {"theme": theme, "error": str(e)[:100]}; print(h, "ERR", str(e)[:80])
    OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
