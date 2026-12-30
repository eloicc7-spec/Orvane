"""V11 · Animates the owner's ChatGPT frame pairs WITHOUT a generative model: every pixel of a car or building comes from the original image.
python still_move.py <01|04|07|08a|08b> <out.mp4> [seconds] [--at t,t,…]        1080×1920, 30 fps, silent. --at writes stills only.
Camera = dolly through a depth map (dep_*.npy, Depth Anything V2 small, Apache-2.0). Light = linear-light difference between frames a and b,
switched on over time. Rain, wet-floor ripples, cloth sway, steam, water and breathing are simulated on top."""
import subprocess, sys
import cv2, numpy as np
D = "/home/user/p02data/v11/"; W, H, FPS = 1080, 1920, 30
K, OUT = sys.argv[1], sys.argv[2]; A = sys.argv[3:]; DUR = float(A[0]) if A and not A[0].startswith("--") else {"01": 4, "04": 4, "07": 6}.get(K, 5)
AT = [float(q) for q in A[A.index("--at") + 1].split(",")] if "--at" in A else None
rng = np.random.default_rng(11); f32 = np.float32
remap = lambda i, x, y, f, **k: cv2.remap(i, np.asarray(x, f32), np.asarray(y, f32), f, **k)
lin = lambda i: (i.astype(f32) / 255) ** 2.2; S = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def img(n): return lin(cv2.resize(cv2.imread(f"{D}in/v10_{n}.png"), (W, H), interpolation=cv2.INTER_LANCZOS4))
def dep(n): return cv2.resize(np.load(f"{D}dep_{n}.npy"), (W, H), interpolation=cv2.INTER_LINEAR)
YY, XX = np.mgrid[0:H, 0:W].astype(f32); blur = lambda a, s: cv2.GaussianBlur(np.asarray(a, f32), (0, 0), s)
def noise_field(sx, sy, seed):                                                          # smooth tileable-in-time noise: two layers that scroll and mix
    r = np.random.default_rng(seed); a = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(f32), (0, 0), sx, sigmaY=sy); return a / a.std()
def dolly(d, t, c, dx=0, dy=0, far=.10):                                               # inverse map of a camera move t (forward), dx, dy; disparity d in 0..1
    g = far + blur(cv2.dilate(d, np.ones((33, 33))), 9); X, Y = XX, YY
    for _ in range(5): z = remap(g, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = 1 - t * z; X = c[0] + (XX - c[0]) * k + dx * z; Y = c[1] + (YY - c[1]) * k + dy * z
    return X.astype(f32), Y.astype(f32)
warp = lambda i, m: remap(i, m[0], m[1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def ease(u): return S(0, 1, u) * .5 + u * .5
def breath(d_mask, t, amp=2.2, T=4.2): return amp * np.sin(2 * np.pi * t / T) * d_mask  # chest rises a couple of pixels


if K == "01":
    a, b = img("01a"), img("01b"); d = dep("01b")
    sky = blur((d < .012).astype(f32), 5) * (1 - S(900, 990, YY))                       # the painted rain is frozen: remove it from the sky, simulate it instead
    base = cv2.medianBlur((np.minimum(a, b) ** (1 / 2.2) * 255).astype(np.uint8), 31); base = blur(lin(base), 6)
    a, b = [i * (1 - sky[..., None]) + base * sky[..., None] for i in (a, b)]
    L = np.maximum(b - a, 0); L = L * np.clip(blur(L.max(2), 14) * 40, 0, 1)[..., None]   # only what the headlights add (ignores small differences between the two renders)
    floor = S(1010, 1150, YY); n1, n2 = noise_field(26, 3.2, 1), noise_field(14, 2, 2); W1 = noise_field(40, 6, 3)
    R = [dict(x=rng.random(1400) * 1.3 - .15, y=rng.random(1400), v=rng.uniform(.85, 1.15, 1400), s=s, n=n, l=l, o=o) for s, n, l, o in ((2.3, 900, 40, .16), (3.1, 420, 80, .24), (4.4, 90, 170, .34))]
    dr = [(rng.uniform(0, W), rng.uniform(1120, 1900), rng.uniform(-.7, DUR)) for _ in range(int(150 * DUR))]
    def g(t): return 0 if t < .55 else (.62 if t < .63 else (.12 if t < .72 else (.85 if t < .78 else .45 if t < .84 else 1 - .25 * np.exp(-(t - .84) * 6))))
    def frame(t):
        u = ease(t / DUR); m = dolly(d, .155 * u, (560, 1010)); rp = (n1[:, :] * np.cos(t * 5.1) + np.roll(n2, int(t * 60) % W, 1) * np.sin(t * 6.3 + 1)) * floor * 2.4
        mx, my = m[0] + rp * .35, m[1] + rp
        for x, y, t0 in dr:                                                            # rings where the drops land
            q = t - t0
            if 0 < q < .55:
                r = 6 + 62 * q * (y / 1500); x0, x1, y0, y1 = [int(v) for v in (max(0, x - r - 8), min(W, x + r + 8), max(0, y - r * .32 - 6), min(H, y + r * .32 + 6))]
                e = np.hypot(XX[y0:y1, x0:x1] - x, (YY[y0:y1, x0:x1] - y) / .3) - r; my[y0:y1, x0:x1] += np.exp(-(e / 4) ** 2) * np.sin(e * .9) * 5 * (1 - q / .55)
        k = g(t); o = warp(a, (mx, my)) + warp(L, (mx, my)) * k * 1.12
        glow = blur(cv2.resize(np.clip(warp(L, m)[:1120] - .25, 0, None) * k, (W // 4, 280)), 16); o[:1120] += cv2.resize(glow, (W, 1120)) * .8
        ra = np.zeros((H, W), np.uint8)
        for q in R:
            for i in range(q["n"]):
                y = (q["y"][i] + t * q["s"] * q["v"][i]) % 1.25 - .12; x = q["x"][i] + y * .035; cv2.line(ra, (int(x * W * 8), int(y * H * 8)), (int((x * W + q["l"] * .055) * 8), int((y * H + q["l"]) * 8)), int(q["o"] * 255), 1, cv2.LINE_AA, 3)
        lit = blur(cv2.resize(o.max(2), (W // 8, H // 8)), 14); lit = cv2.resize(lit, (W, H)); ra = blur(ra, .7) / 255 * (1 - .6 * floor)
        return o + (ra * (.045 + lit * 1.6))[..., None] * np.float32((1.1, 1, .92))
elif K == "04":
    a, b = img("04a"), img("04b"); d = dep("04b"); c = (540, 1040); TY = [518, 675, 767, 827, 870, 901, 925, 944, 958, 969, 978, 988]   # screen height of each tube (1080×1920)
    zt = np.log(1 / (c[1] - np.array(TY, f32))); zi = np.maximum(np.abs(XX - c[0]) * .80, np.maximum((YY - c[1]) * .80, (c[1] - YY) * .92)); box = blur(np.clip(zi, 0, 900) / 900, 2); zp = -np.log(np.clip(zi, 40, 900))
    car = S(.10, .2, d) * S(930, 960, YY) * (1 - S(1300, 1330, YY)); L = b - a          # signed: also carries the small fall in the first pair
    T = np.array([0, 0] + list(np.array([.55, .95, 1.30, 1.60, 1.86, 2.08, 2.26, 2.40, 2.52, 2.62])), f32); ws = np.stack([np.exp(-((zp - z) / .30) ** 2) for z in zt[2:]]) + 1e-5; ws /= ws.sum(0)
    for i, y in enumerate(TY[2:]):                                                     # the tube itself belongs to one switch only
        h = max(4, int((y - (TY[i + 1])) * .36)); q = slice(y - h, y + min(h, 26)); x0 = int(540 - (c[1] - y) * 1.22); ws[:, q, max(0, x0):1080 - x0] *= 0; ws[i, q, max(0, x0):1080 - x0] = 1
    ws = np.stack([blur(w, 1.2) for w in ws])
    def on(q): return 0 if q < 0 else (.75 if q < .05 else .18 if q < .10 else 1 + .22 * np.exp(-(q - .1) * 7))
    def frame(t):
        k = sum(w * on(t - q) for w, q in zip(ws, T[2:])); o = np.clip(a + L * k[..., None], 0, None); o = warp(o, dolly(box, .17 * ease(t / DUR), c))
        gl = blur(cv2.resize(np.clip(o - .55, 0, None), (W // 4, H // 4)), 12); return o + cv2.resize(gl, (W, H)) * .55
elif K == "07":
    b = img("07b"); d = dep("07b"); u8 = (np.clip(b, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    # cloth mattes (hand-drawn on the 1080×1920 frame, refined with the depth edge)
    Lc = np.array([(108, 80), (437, 60), (425, 180), (398, 320), (360, 500), (318, 650), (287, 760), (284, 850), (297, 960), (330, 1045), (385, 1110), (438, 1140), (425, 1165), (380, 1180), (350, 1195), (300, 1235), (255, 1262), (108, 1300)]); Rc = np.array([(827, 30), (1080, 15), (1080, 1355), (1010, 1350), (905, 1330), (880, 1290), (925, 1180), (965, 1060), (985, 960), (990, 860), (975, 740), (940, 560), (900, 400), (860, 220)])
    def matte(P): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [P], 255); return m
    ml, mr = matte(Lc), matte(Rc); gc = np.full((H, W), cv2.GC_BGD, np.uint8); al = []
    for m in (ml, mr):
        big, sm = cv2.dilate(m, np.ones((41, 41))), cv2.erode(m, np.ones((41, 41))); x0, x1 = np.where(big.any(0))[0][[0, -1]]; g_ = np.where(sm > 0, 1, np.where(big > 0, np.where(m > 0, 3, 2), 0)).astype(np.uint8)
        cv2.grabCut(u8, g_, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK); q = cv2.medianBlur(((g_ == 1) | (g_ == 3)).astype(np.uint8) * 255, 9); al.append(blur(q.astype(f32) / 255, 1.3))
    hole = (cv2.dilate(((al[0] + al[1]) > .05).astype(np.uint8), np.ones((9, 9))) * 255); inner = cv2.erode(hole, np.ones((151, 151))); half = lambda i: cv2.resize(i, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    bg = lin(cv2.resize(cv2.inpaint(half(u8), (half(hole) > 0).astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)); hm = blur(hole.astype(f32) / 255, 2)[..., None]; bg = b * (1 - hm) + bg * hm
    vase = S(.0, 1, 1 - S(150, 215, XX)) * S(560, 640, YY); edgeL, edgeR = al[0] * (1 - vase), al[1]                        # vase and twigs stay still
    pool = S(880, 895, YY) * (1 - S(1005, 1022, YY)) * (XX > 290) * (XX < 830) * (1 - np.clip(al[0] + al[1], 0, 1)); pool = blur(pool.astype(f32), 5); wn, wn2 = noise_field(30, 2.2, 5), noise_field(18, 1.6, 6); st = [noise_field(s, s * 1.7, 7 + i) for i, s in enumerate((9, 16))]
    drop = np.clip((YY - 60) / 1240, 0, 1)
    def sway(t, ph, sg):                                                               # travelling wave from the rail to the hem
        gust = .55 + .45 * np.sin(2 * np.pi * t / 5.3 + ph); A_ = drop ** 1.7; w1 = np.sin(2 * np.pi * (t / 3.1 - drop * .85) + ph); w2 = np.sin(2 * np.pi * (t / 1.7 - drop * 1.6 + XX / 520) + ph * 2)
        return sg * A_ * (40 * gust * w1 + 11 * w2 + 20 * gust), A_ * 6 * w2
    def frame(t):
        u = ease(t / DUR); rx = (np.roll(wn, int(t * 26) % W, 1) * np.cos(t * 1.9) + np.roll(wn2, -int(t * 34) % W, 1) * np.sin(t * 2.3)) * pool; back = remap(bg, XX + rx * 2.2, YY + rx * 1.3, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); back *= (1 + .05 * rx * pool)[..., None]
        for al_, ph, sg in ((edgeL, 0, 1), (edgeR, 1.9, -1)):
            sx, sy = sway(t, ph, sg); m = ((XX - sx).astype(f32), (YY - sy).astype(f32)); aw = remap(al_, *m, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]; back = back * (1 - aw) + remap(b, *m, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * aw
        back = back * (1 - (vase * al[0])[..., None]) + b * (vase * al[0])[..., None]
        cx, cy = 658, 1018; up = np.clip((cy - YY) / 125, 0, 1.3); wd = 5 + 20 * up; q = np.exp(-((XX - cx - 13 * np.sin(up * 5 - t * 2.6) * up) / wd) ** 2) * S(0, .12, up) * (1 - S(.55, 1.25, up)); s_ = np.roll(st[0], -int(t * 55), 0) * .6 + np.roll(st[1], -int(t * 38), 0) * .7
        back += (q * np.clip(.35 + s_ * .4, 0, 1.4) * .16)[..., None] * np.float32((.95, .92, 1)); return warp(back, dolly(d, .115 * u, (640, 900), far=.06))
else:
    b = img(K); d = dep(K); body = blur((d > (.27 if K == "08a" else .20)).astype(f32) * (YY > 670) * (YY < 1420) * (XX > 250) * (XX < 880), 9)
    tor = S(800, 1000, YY) * (1 - S(1150, 1400, YY)) * body; hd = (1 - S(800, 1000, YY)) * body; lamp = np.exp(-(((XX - 572) / 520) ** 2 + ((YY - 215) / 620) ** 2)); hi = np.clip(b.max(2) - .22, 0, None) * (d < .06) * (YY > 560) * (YY < 1140) * (XX > 200); tw = noise_field(5, 5, 9)
    def frame(t):
        br = np.sin(2 * np.pi * t / 3.9 - 1.2); X = XX - (XX - 565) * .011 * br * tor; Y = YY + (br * 3.2) * tor + (br * 2.2 + 1.2 * np.sin(t * .9)) * hd; Xh = X - hd * 1.6 * np.sin(t * .7)
        o = remap(b, Xh.astype(f32), Y.astype(f32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if K == "08a": fl = 1 - .07 * (np.sin(t * 31) > .93) - .035 * (np.sin(t * 47 + 1) > .8); o = o * (1 - lamp * (1 - fl))[..., None]
        else: o += (hi * .5 * np.sin(t * 5 + tw * 4))[..., None] * b                                                                       # city lights flicker
        return warp(o, dolly(d, .085 * ease(t / DUR), (572, 880), far=.12))


def fin(o):                                                                            # soft shoulder, grain, 8 bit
    o = np.clip(o, 0, None); o = np.where(o > .8, .8 + .2 * (1 - np.exp(-(o - .8) / .2)), o) ** (1 / 2.2); o = o + (o - blur(o, 1.4)) * .35
    return (np.clip(o + rng.normal(0, .009, (H, W, 1)).astype(f32), 0, 1) * 255).astype(np.uint8)


if __name__ == "__main__":
    if AT: cv2.imwrite(OUT, np.hstack([cv2.resize(fin(frame(t)), (540, 960), interpolation=cv2.INTER_AREA) for t in AT])); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for k in range(round(DUR * FPS)): p.stdin.write(fin(frame(k / FPS)).tobytes())
    p.stdin.close(); p.wait()
