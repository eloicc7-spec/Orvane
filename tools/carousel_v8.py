"""Two-slide carousel (1080×1350) from own 3D stills: python carousel_v8.py still1.png still2.png out_dir"""
import sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1350; FT = "/home/user/p02data/fonts/"


def slide(src, cy, lines, y, out, mark=False, x=W / 2, sz=72):
    a = cv2.imread(src).astype(np.float32) / 255; h, w = a.shape[:2]; k = W / w; a = cv2.resize(a, (W, int(h * k)), interpolation=cv2.INTER_LANCZOS4); t = int(np.clip(cy * a.shape[0] - H / 2, 0, a.shape[0] - H)); a = np.clip(a[t:t + H], 0, 1)
    b = np.clip(a - .6, 0, 1); a = 1 - (1 - a) * (1 - np.clip(cv2.GaussianBlur(b, (0, 0), 14) + .7 * cv2.GaussianBlur(b, (0, 0), 50), 0, 1) * .8); a += np.random.default_rng(1).normal(0, .009, (H, W, 1))
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)[:, :, ::-1]); d = ImageDraw.Draw(im); f = ImageFont.truetype(FT + "BodoniModa.ttf", sz)
    for l, c in lines: d.text((x, y), l, font=f, fill=c, anchor="mm"); y += sz * 1.3
    if mark: d.text((W / 2, H - 70), "O R V A N E", font=ImageFont.truetype(FT + "BodoniModa.ttf", 26), fill=(244, 239, 230), anchor="mm")
    im.save(out, quality=95)


IV, CH = (244, 239, 230), (226, 190, 122); a, b, o = sys.argv[1:]
slide(a, .5, [("Durante", IV), ("mucho tiempo", IV), ("no vi ningún", IV), ("camino.", IV)], 900, f"{o}/V8_carrusel_1.jpg", x=770, sz=68); slide(b, .62, [("Hasta que", IV), ("miré atrás.", CH)], 560, f"{o}/V8_carrusel_2.jpg", True, sz=84)
