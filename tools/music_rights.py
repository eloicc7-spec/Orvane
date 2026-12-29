"""Read-only check: can a song be attached legally at publish time through Zernio?
TikTok: Commercial Music Library (CML) trending charts per country (Zernio exposes ONLY the top-100 trending per country,
no full-catalog search) → match titles. Instagram: Meta's licensed-for-third-party-apps catalog (needs an account
connected with Facebook Login). GET requests only — nothing is posted or changed.
python music_rights.py "<song 1>" "<song 2>" ...   (run from the ViceCrypta pipeline env; uses its Zernio client)"""
import json, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request
# Standalone minimal Zernio client (no dependency on any other project). The API key is never read or stored here:
# the session's network proxy injects it for zernio.com (ORVANE must have ITS OWN Zernio key/accounts in its environment).
class Z:
    BASE = "https://zernio.com/api"
    PLACEHOLDER = "Bearer injected-by-proxy"
    @staticmethod
    def call(method, path, query=None):
        url = Z.BASE + path + ("?" + urllib.parse.urlencode(query) if query else "")
        req = urllib.request.Request(url, headers={"Authorization": Z.PLACEHOLDER, "Accept": "application/json"}, method=method)
        return json.loads(urllib.request.urlopen(req, timeout=60).read() or b"{}")
CC = [None, "ES", "US", "GB", "FR", "DE", "IT", "MX", "BR", "AE", "NL", "PT", "AR", "CO", "CH", "AT", "BE", "CA", "AU", "TR"]
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()).strip()
accs = {a["platform"]: a["_id"] for a in Z.call("GET", "/v1/accounts").get("accounts", []) if a.get("isActive")}
pool = {}
for cc in CC:
    r = Z.call("GET", f"/v1/accounts/{accs['tiktok']}/tiktok/commercial-music", {} if cc is None else {"countryCode": cc})
    for t in r.get("tracks", []):
        pool[t["id"]] = t | {"cc": cc or "global"}
out = {"tiktok_cml_trending_tracks": len(pool), "songs": {}}
for s in sys.argv[1:]:
    hits = [t for t in pool.values() if norm(s) == norm(t.get("name", "")) or (len(s) > 5 and norm(s) in norm(t.get("name", "")))]
    ig = None
    try:
        url = Z.BASE + f"/v1/accounts/{accs['instagram']}/instagram/audio?" + urllib.parse.urlencode({"audioType": "music", "q": s})
        ig = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": Z.PLACEHOLDER}), timeout=60).read()).get("audio", [])
        ig = [(a.get("title"), a.get("displayArtist"), a.get("audioId")) for a in ig][:3]
    except urllib.error.HTTPError as e:
        ig = json.loads(e.read()).get("code")
    out["songs"][s] = {"tiktok_cml": [(h["name"], h.get("artist"), h["cc"], (h.get("clip") or {}).get("id") or h["id"]) for h in hits[:3]], "instagram": ig}
print(json.dumps(out, indent=1, ensure_ascii=False))
