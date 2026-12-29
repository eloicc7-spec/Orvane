"""Contact sheets of the V7 survey: python sb7_sheets.py <cat> → v7/sheets/<cat>_<n>.jpg (label = index into sheet list json)"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path("/home/user/p02data/v7"); S = D / "sheets"; S.mkdir(exist_ok=True)
C, R, TW, TH = 11, 11, 168, 112
def sheet(a):
    cat, n, xs, base = a
    im = Image.new("RGB", (C * TW, R * TH)); d = ImageDraw.Draw(im); f = ImageFont.load_default(16)
    for k, x in enumerate(xs):
        try: t = Image.open(D / "th" / f"{x['id']}.jpg").convert("RGB")
        except Exception: continue
        t.thumbnail((TW - 2, TH - 2)); px, py = k % C * TW, k // C * TH
        im.paste(t, (px + (TW - t.width) // 2, py))
        s = str(base + k); d.rectangle((px, py, px + 9 * len(s) + 4, py + 17), fill=(0, 0, 0)); d.text((px + 2, py), s, fill=(255, 230, 0), font=f)
    im.save(S / f"{cat}_{n:02d}.jpg", quality=85)
if __name__ == "__main__":
    db = json.loads((D / "sb.json").read_text()); jobs = []
    for cat in sys.argv[1:]:
        xs = [x for x in db.values() if x["cat"] == cat and not x["ed"] and (D / "th" / f"{x['id']}.jpg").exists()]
        (S / f"{cat}.json").write_text(json.dumps([x["id"] for x in xs])); print(cat, len(xs))
        jobs += [(cat, i // (C * R), xs[i:i + C * R], i) for i in range(0, len(xs), C * R)]
    with ProcessPoolExecutor(4) as ex: list(ex.map(sheet, jobs))
