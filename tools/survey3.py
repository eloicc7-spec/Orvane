"""Phase-3 Mixkit survey: themed queries × pages 1-2, licence read per clip page (read-only). Skips ids already logged.
python survey3.py out.jsonl q1 q2 ..."""
import json, re, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
import stock
known = set(re.findall(r"-(\d+)/\t", open(stock.LIC).read()))
seen = set()
out = open(sys.argv[1], "a")
for q in sys.argv[2:]:
    for page in (1, 2):
        url = f"https://mixkit.co/free-stock-video/{q}/" + (f"?page={page}" if page > 1 else "")
        try:
            html = stock.http(url).decode("utf-8", "replace")
        except Exception:
            break
        ids = []
        for path, vid in re.findall(r'href="(/free-stock-video/[a-z0-9-]+-(\d+)/)"', html):
            if vid not in seen and vid not in known:
                seen.add(vid); ids.append(path)
        for path in ids[:18]:
            try:
                r = stock.inspect("https://mixkit.co" + path)
                if r["commercial_ok"]:
                    out.write(json.dumps({"q": q, **r}) + "\n"); out.flush()
            except Exception:
                pass
