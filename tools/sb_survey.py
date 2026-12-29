"""Storyblocks public search pages (read-only): parse schema.org VideoObjects → id, description, resolution, duration,
editorial flag (descriptions starting 'CITY, COUNTRY - DATE:' are editorial-only on stock sites), clip page URL."""
import json, re, sys, time, urllib.request, urllib.parse
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124"}
OUT = "/home/user/p02data/v6/storyblocks.json"
Q = {"supercar": ["lamborghini", "ferrari", "supercar night", "mclaren", "porsche 911 night", "rolls royce"],
     "yacht": ["superyacht", "luxury yacht aerial", "yacht party"], "mansion": ["luxury mansion", "villa infinity pool", "luxury penthouse"],
     "money": ["money cash", "counting money"], "watch": ["luxury watch", "rolex"], "moto": ["motorcycle night", "superbike"],
     "travel": ["private jet", "helicopter luxury", "monaco", "dubai luxury", "first class"], "apres": ["apres ski", "courchevel", "ski chalet luxury", "st moritz"]}
ED = re.compile(r"^[A-Z][A-Za-z .'-]+,\s*[A-Z][A-Za-z .'-]+\s*[-–—]\s*[A-Z][a-z]+ \d{1,2},? \d{4}|\b(EDITORIAL|editorial use)\b")
res = []
for cat, qs in Q.items():
    for q in qs:
        time.sleep(2.5)
        try:
            h = urllib.request.urlopen(urllib.request.Request("https://www.storyblocks.com/video/search/" + urllib.parse.quote(q.replace(" ", "-")), headers=UA), timeout=40).read().decode("utf8", "replace")
        except Exception as e:
            print("fail", q, e); continue
        slugs = dict((m.group(2), m.group(0)) for m in re.finditer(r"/video/stock/[a-z0-9-]+-([a-z0-9]{6,})", h) for _ in [0] if True for m in [m] if m) if False else {}
        for m in re.finditer(r"/video/stock/([a-z0-9-]+?)-([a-z0-9]{9,})(?=[\"'?])", h):
            slugs[m.group(2)] = "https://www.storyblocks.com" + m.group(0)
        n = 0
        for blk in re.findall(r'\{\s*"@context": "http://schema.org",\s*"@type": "VideoObject".*?\}', h, re.S):
            g = lambda k: (re.search(rf'"{k}": "([^"]*)"', blk) or [None, None])[1]
            vid = g("identifier")
            if not vid: continue
            d = g("description") or ""
            res.append({"cat": cat, "q": q, "id": vid, "desc": d, "w": g("width"), "h": g("height"), "dur": g("duration"),
                        "editorial": bool(ED.search(d)), "thumb": g("thumbnailUrl"), "page": slugs.get(vid), "popularity": g("interactionCount")})
            n += 1
        print(cat, q, n)
json.dump(res, open(OUT, "w"), indent=0)
