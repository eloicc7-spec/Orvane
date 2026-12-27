"""Verify public follower counts on TikTok (profile JSON) and Instagram (og:description) — read-only, polite pacing."""
import json, re, sys, time, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36", "Accept-Language": "en-US"}
def get(u):
    time.sleep(2)
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf8", "replace")
    except Exception: return ""
out = {}
for h in sys.argv[2:]:
    tt = get(f"https://www.tiktok.com/@{h}")
    f = re.search(r'"followerCount":(\d+)', tt); l = re.search(r'"heartCount":(\d+)', tt); v = re.search(r'"videoCount":(\d+)', tt)
    ig = get(f"https://www.instagram.com/{h}/")
    m = re.search(r'content="([\d.,KMB]+) Followers, [\d.,KMB]+ Following, ([\d.,KMB]+) Posts', ig)
    out[h] = {"tiktok": {"followers": int(f.group(1)), "likes": int(l.group(1)), "videos": int(v.group(1)), "url": f"https://www.tiktok.com/@{h}"} if f and int(f.group(1)) > 1000 else None,
              "instagram": {"followers": m.group(1), "posts": m.group(2), "url": f"https://www.instagram.com/{h}/"} if m else None, "checked": time.strftime("%Y-%m-%d")}
    print(h, out[h]["tiktok"] and out[h]["tiktok"]["followers"], out[h]["instagram"] and out[h]["instagram"]["followers"])
json.dump(out, open(sys.argv[1], "w"), indent=1)
