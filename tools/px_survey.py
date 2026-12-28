"""Pixabay survey for the V5 pilots: query → candidates whose TAGS contain a required word (search alone is too loose);
≥1920 px or vertical. Writes research jsonl + one contact sheet per pilot (thumbnails, for selection only)."""
import io, json, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import pixabay as PX
OUT = Path("/home/user/p02data/v5/survey"); OUT.mkdir(parents=True, exist_ok=True)
PLAN = {
 "dark": [("supercar", ["supercar", "sports car", "lamborghini", "ferrari", "porsche", "mclaren"]), ("lamborghini", ["lamborghini"]), ("porsche", ["porsche"]),
          ("ferrari", ["ferrari"]), ("car headlights night", ["headlight"]), ("sports car night", ["night"]), ("car interior night", ["interior", "dashboard"]),
          ("steering wheel", ["steering"]), ("exhaust", ["exhaust"]), ("garage car", ["garage"]), ("tunnel driving", ["tunnel"]), ("night drive city", ["night"]),
          ("rolex", ["rolex", "watch"]), ("luxury watch", ["watch"]), ("rolls royce", ["rolls"]), ("mercedes amg", ["amg", "mercedes"])],
 "apres": [("courchevel", ["courchevel"]), ("st moritz", ["moritz"]), ("ski resort", ["ski"]), ("skiing powder", ["powder", "ski"]), ("ski pov", ["ski"]),
           ("apres ski", ["apres", "après", "ski"]), ("chalet", ["chalet"]), ("hot tub snow", ["hot tub", "jacuzzi", "whirlpool"]), ("champagne", ["champagne"]),
           ("snowboard", ["snowboard"]), ("helicopter mountains", ["helicopter"]), ("chairlift", ["chairlift", "chair lift", "ski lift"]), ("alps snow", ["alps"])],
 "dream": [("monaco", ["monaco"]), ("monte carlo", ["monte"]), ("superyacht", ["yacht"]), ("yacht sea", ["yacht"]), ("speedboat", ["speedboat", "motorboat"]),
           ("amalfi", ["amalfi"]), ("positano", ["positano"]), ("saint tropez", ["tropez"]), ("mykonos", ["mykonos"]), ("ibiza sunset", ["ibiza"]),
           ("beach club", ["beach club", "club"]), ("villa pool", ["villa", "pool"]), ("infinity pool", ["infinity"]), ("private jet", ["jet"]),
           ("helicopter coast", ["helicopter"]), ("convertible", ["convertible", "cabrio"]), ("cote d azur", ["riviera", "azur", "cannes", "nice"])],
}
seen = set()
for pilot, qs in PLAN.items():
    rows = []
    for q, req in qs:
        for vert in (False, True):
            try:
                res = PX.search(q, 60, 1920 if not vert else 1080, vert)
            except Exception as e:
                print("fail", q, e); continue
            for r in res:
                tags = r["tags"].lower()
                if r["id"] in seen or not any(w in tags for w in req):
                    continue
                seen.add(r["id"]); rows.append({"pilot": pilot, "q": q, **r})
    (OUT / f"{pilot}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    # contact sheet
    W, Hh, cols = 200, 113, 8
    sheet = Image.new("RGB", (cols * (W + 4), ((len(rows) + cols - 1) // cols) * (Hh + 18) + 4), "black"); d = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(r["thumb"], headers=PX.UA), timeout=20).read())).convert("RGB")
            im.thumbnail((W, Hh))
        except Exception:
            im = Image.new("RGB", (W, Hh), "gray")
        x, y = (i % cols) * (W + 4), (i // cols) * (Hh + 18)
        sheet.paste(im, (x, y)); d.text((x + 2, y + Hh + 2), f"{r['id']} {r['best']}{' V' if r['vertical'] else ''}", fill="yellow")
    sheet.save(OUT / f"{pilot}_sheet.jpg", quality=80)
    print(pilot, len(rows))
