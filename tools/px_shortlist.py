"""Shortlist Pixabay survey rows per pilot (strong luxury tags, resolution, popularity) → sheet of 48 for visual review."""
import io, json, sys, urllib.request, math
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent)); import pixabay as PX
S = Path("/home/user/p02data/v5/survey")
STRONG = {"dark": ["lamborghini", "ferrari", "porsche", "mclaren", "supercar", "headlight", "night", "rolex", "watch", "rolls", "amg", "exhaust", "steering", "tunnel", "luxury"],
          "apres": ["ski", "snow", "alps", "chalet", "champagne", "powder", "snowboard", "helicopter", "lift", "mountain", "luxury", "jacuzzi", "hot tub"],
          "dream": ["yacht", "monaco", "speedboat", "amalfi", "positano", "villa", "infinity", "jet", "helicopter", "convertible", "sunset", "luxury", "riviera", "mykonos", "ibiza"]}
BAD = ["toy", "model", "game", "render", "3d", "animation", "cartoon", "traffic jam", "parking lot", "old", "rust", "abandoned", "cgi", "drawing", "timelapse", "time-lapse"]
for pilot in sys.argv[1:]:
    rows = [json.loads(l) for l in open(S / f"{pilot}.jsonl")]
    def score(r):
        t = r["tags"].lower(); w, h = map(int, r["best"].split("x"))
        return sum(k in t for k in STRONG[pilot]) * 2 - sum(b in t for b in BAD) * 5 + (2 if max(w, h) >= 3840 else 0) + (2 if r["vertical"] else 0) + math.log10(1 + (r.get("downloads") or 0))
    rows.sort(key=lambda r: -score(r)); top = rows[:48]
    (S / f"{pilot}_top.json").write_text(json.dumps(top, indent=0))
    W, Hh, cols = 240, 135, 8
    sheet = Image.new("RGB", (cols * (W + 4), 6 * (Hh + 18)), "black"); d = ImageDraw.Draw(sheet)
    for i, r in enumerate(top):
        im = Image.new("RGB", (W, Hh), "gray")
        for k in range(4):
            try:
                import time; time.sleep(1.5 + 10 * k)
                im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(r["thumb"], headers=PX.UA), timeout=30).read())).convert("RGB"); im.thumbnail((W, Hh)); break
            except Exception: pass
        x, y = (i % cols) * (W + 4), (i // cols) * (Hh + 18); sheet.paste(im, (x, y))
        d.text((x + 2, y + Hh + 2), f"{i}:{r['id']} {r['best']}{' V' if r['vertical'] else ''}", fill="yellow")
    sheet.save(f"/tmp/claude-0/s/574799173136/scratchpad/{pilot}_top.jpg", quality=85); print(pilot, len(rows))
