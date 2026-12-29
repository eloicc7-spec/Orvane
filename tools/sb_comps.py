"""Storyblocks watermarked comps (public P1080 previews shown on each clip page) for a PRIVATE, non-commercial quality test.
Watermarks are kept untouched. Files: /home/user/p02data/footage/sbwm_<id>.mp4 (git-ignored, never published)."""
import json, re, sys, time, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124"}
DB = {x["id"]: x for x in json.load(open("/home/user/p02data/v6/storyblocks.json"))}
for vid in sys.argv[1:]:
    out = f"/home/user/p02data/footage/sbwm_{vid}.mp4"
    try:
        open(out); continue
    except OSError:
        pass
    page = DB.get(vid, {}).get("page")
    if not page:
        print("no page", vid); continue
    time.sleep(2)
    h = urllib.request.urlopen(urllib.request.Request(page, headers=UA), timeout=40).read().decode("utf8", "replace")
    urls = sorted(set(re.findall(r"https://d2j2uxe7jasn0r\.cloudfront\.net/watermarks/video/[^\"' ]+?__P(?:1080|720|360)\.mp4", h)), key=lambda u: -int(u.rsplit("__P", 1)[1][:-4]))
    if not urls:
        print("no preview", vid); continue
    data = urllib.request.urlopen(urllib.request.Request(urls[0], headers=UA), timeout=120).read()
    open(out, "wb").write(data)
    print(vid, urls[0].rsplit("__", 1)[1], len(data) // 1024, "KB")
