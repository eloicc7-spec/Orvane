"""V12-E · Shots of ONE man built from the owner's ChatGPT pairs 19-22 and 08, without a generative model (0 USD).
python same_man.py <shot> <out.mp4> [--at t,t,…]   (list of shots: SHOTS at the end)   1080×1920, 30 fps, silent
Light is always the thread: every switch is the real a/b difference, masked. Performance is limited to what a photograph can hold: breath, typing fingers,
hand-held camera. The run is told with jump cuts (stride / mirrored stride), never by sliding a frozen pose."""
import subprocess, sys
import cv2, numpy as np
V = "/home/user/p02data/"; W, H, FPS = 1080, 1920, 30; f32 = np.float32; rng = np.random.default_rng(12)
YY, XX = np.mgrid[0:H, 0:W].astype(f32); blur = lambda a, s: cv2.GaussianBlur(np.asarray(a, f32), (0, 0), s); S = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda i: (i.astype(f32) / 255) ** 2.2; path = lambda n: f"{V}v11/in/v10_{n}.png" if n[:2] == "08" else f"{V}v12/in/{n}.png"
def img(n): return lin(cv2.resize(cv2.imread(path(n)), (W, H), interpolation=cv2.INTER_LANCZOS4))
def dep(n): return cv2.resize(np.load(f"{V}{'v11' if n[:2] == '08' else 'v12'}/dep_{n}.npy"), (W, H))
remap = lambda i, x, y, f=cv2.INTER_CUBIC: cv2.remap(i, np.asarray(x, f32), np.asarray(y, f32), f, borderMode=cv2.BORDER_REPLICATE)
def ell(cx, cy, rx, ry, s=1): return np.exp(-(((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2) * s)
def hand(t, sd, a=5): return a * (np.sin(t * 2.1 + sd) + .5 * np.sin(t * 4.7 + sd * 2) + .22 * np.sin(t * 9.3 + sd * 3)), a * (np.sin(t * 1.7 + sd * 1.3 + 1) + .5 * np.sin(t * 5.3 + sd) + .25 * np.sin(t * 8.1 + sd)), .0011 * a / 5 * (np.sin(t * 1.3 + sd) + .4 * np.sin(t * 3.9))
class View:                                                                            # framing (centre, zoom) drifting from A to B, hand-held, with depth parallax
    def __init__(s, d, A, B, dur, sd=0, a=5, par=10): s.d, s.A, s.B, s.dur, s.sd, s.a, s.par = blur(d, 9), A, B, dur, sd, a, par
    def __call__(s, t):
        u = t / s.dur; cx, cy, z = [p + (q - p) * u for p, q in zip(s.A, s.B)]; hx, hy, r = hand(t, s.sd, s.a); hw, hh = W / 2 / z, H / 2 / z; cx = np.clip(cx, hw + 14, W - hw - 14) if z > 1.04 else 540; cy = np.clip(cy, hh + 14, H - hh - 14) if z > 1.04 else 960
        z = max(z, 1.03); x, y = (XX - 540) / z, (YY - 960) / z; X = cx + x + r * y + hx / z ** .5; Y = cy + y - r * x + hy / z ** .5; p = remap(s.d, X, Y, cv2.INTER_LINEAR) - .5
        return X - p * hx * s.par / 10, Y - p * hy * s.par / 10
def stops(o, k): return o * 2.0 ** k
def flick(q, up=True):                                                                 # a lamp that strikes: 0→1 (or 1→0) with two stutters
    k = 0 if q < 0 else .8 if q < .04 else .15 if q < .10 else .9 if q < .14 else .35 if q < .18 else 1; return k if up else 1 - k
def breathe(t, tor, hd, cx, cy, T=3.4, a=1): b = np.sin(2 * np.pi * t / T); return -(XX - cx) * .010 * a * b * tor, a * (3 * b * tor + (2 * b + 1.4 * np.sin(t * 1.1)) * hd)
def person(d, th, x0, x1, y0, y1, neck): m = blur(((d > th) & (XX > x0) & (XX < x1) & (YY > y0) & (YY < y1)).astype(f32), 9); return m * S(neck - 40, neck + 60, YY) * (1 - S(y1 - 200, y1, YY)), m * (1 - S(neck - 40, neck + 60, YY))


def workshop(A, B, dur, off=True, sd=1):                                               # 21: the tubes die row by row from the far end; only his lamp stays
    a, b = img("21a"), img("21b"); d = dep("21b"); v = View(d, A, B, dur, sd); L = a - b; ty = np.array([606, 572, 524, 450, 336, 163], f32); zt = 640 - ty; T = [.20, .36, .52, .70, .92, 1.20]
    zi = np.maximum(np.maximum(np.abs(XX - 540) * .82, (YY - 640) * .38), 640 - YY); man = blur((d > .42).astype(f32) * (YY > 600), 6); zi = np.maximum(blur(np.clip(zi, 20, 900), 3), man * 300); lg = np.log(zi); w = np.stack([g_ * np.exp(-((lg - np.log(z)) / 1.5) ** 2) for z, g_ in zip(zt, (.05, .07, .10, .16, .26, .36))]); w /= w.sum(0)     # room light: falls in steps, a little sooner near the row that dies
    tube = np.clip(blur(cv2.dilate(((a.min(2) > .62) & (YY < 640)).astype(f32), np.ones((13, 13))), 3), 0, 1); mid = [900, 589, 548, 487, 393, 250, -9]; w = np.stack([q * (1 - tube) + tube * ((YY < mid[j]) & (YY >= mid[j + 1])) for j, q in enumerate(w)])
    tor, hd = person(d, .42, 370, 710, 660, 1240, 790)
    def f(t):
        k = sum(q * (flick(t - s_, False) if off else 0) for q, s_ in zip(w, T)); o = np.clip(b * (1 + .03 * np.sin(t * 23)) + L * k[..., None], 0, None); dx, dy = breathe(t, tor, hd, 540, 900); work = np.sin(2 * np.pi * t * 1.15) * tor; X, Y = v(t)
        return remap(o, X + remap(dx + work * 2.6, X, Y, 1), Y + remap(dy + np.abs(work) * 2, X, Y, 1))
    return f


def laptop(A, B, dur, on=None, dawn=None, sd=2, a=5):                                  # 19: the screen is the only light; fingers type; the window turns to dawn
    p, q = img("19a"), img("19b"); d = dep("19a"); v = View(d, A, B, dur, sd, a); bl = p[..., 0] - .75 * p[..., 2]; m = np.clip(blur(np.clip(bl, 0, None) * 26, 5), 0, 1); m = np.maximum(m, ell(960, 1040, 75, 130) ** .5 * (bl > .02)); m = blur(m, 4)[..., None]
    dark = p * .10 * (1 - .8 * m); lf, rt = ell(845, 1108, 34, 26), ell(885, 1118, 30, 24); hd = ell(640, 800, 130, 150); arm = ell(740, 1080, 120, 60); jit = np.random.default_rng(3).normal(0, 1, (400, 4))
    def f(t):
        base = p if dawn is None else p + (q - p) * S(dawn[0], dawn[1], t); s = 1 + (.10 if int(t * 7.3 + 1.7 * np.sin(t * 2)) % 3 == 0 else 0) - .05 * np.sin(t * 17); k = 1 if on is None else flick(t - on)
        o = dark + (base - dark) * np.clip(m * k * s + (1 - m) * (k * .85 + .15), 0, 1.15); X, Y = v(t); y1, y2 = np.sin(t * 38) * (np.sin(t * 5.1) > -.4), np.sin(t * 33 + 1.4) * (np.sin(t * 6.3 + 2) > -.3); g = jit[int(t * 10) % 400] if dawn else (0, 0, 0, 0)
        ux = hd * (1.5 * np.sin(t * 1.3) + 2.6 * g[0]) + arm * (1.2 * np.sin(t * 7) + 2 * g[2]); uy = lf * 4.2 * y1 + rt * 4.2 * y2 + hd * (1.8 * np.sin(t * 1.9) + 2.2 * g[1])
        return stops(remap(o, X + remap(ux, X, Y, 1), Y + remap(uy, X, Y, 1)), .55)
    return f


_run = {}
def runner(A, B, dur, mirror=False, lamp=(.12, None), sd=3, sp=.30):                   # 20: he runs; the street rushes past behind him, he bounces with the step
    if not _run:
        a, b = img("20a"), img("20b"); u8 = (a ** (1 / 2.2) * 255).clip(0, 255).astype(np.uint8); g = np.full((H, W), cv2.GC_BGD, np.uint8); d = dep("20a"); box = (XX > 425) & (XX < 740) & (YY > 632) & (YY < 1392); g[box] = cv2.GC_PR_BGD
        g[ell(590, 860, 95, 110) > .37] = 1; g[ell(588, 690, 34, 40) > .37] = 1; g[ell(590, 1040, 72, 50) > .37] = 1; g[ell(598, 1348, 23, 17) > .37] = 1; g[box & (d > .30) & (YY < 1375)] = np.where(g[box & (d > .30) & (YY < 1375)] == 1, 1, 3); cv2.grabCut(u8, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
        m = ((g == 1) | (g == 3)).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(m); m = (lb == 1 + st[1:, 4].argmax()).astype(np.uint8); al = blur(m, 1.4); hole = cv2.dilate(m, np.ones((21, 21))); hole[1330:1420, 540:660] = cv2.dilate(m, np.ones((45, 25)))[1330:1420, 540:660]; h2 = lambda i: cv2.resize(i, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        def fill(i): u = (np.clip(i, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8); q = lin(cv2.resize(cv2.inpaint(h2(u), (h2(hole * 255) > 0).astype(np.uint8), 5, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)); k = blur(hole, 2)[..., None]; return i * (1 - k) + q * k
        _run.update(a=a, b=b, al=al, pa=fill(a), pb=fill(b), d=d); cv2.imwrite(V + "v12/run_matte.jpg", al * 255)
    R = _run; v = View(R["d"], A, B, dur, sd, 9); vp = (590, 1165); near = np.clip(np.hypot((XX - vp[0]) / 560, (YY - vp[1]) / 900), 0, 1.6)
    def f(t):
        k = 1 if lamp is None else (flick(t - lamp[0])) * (1 if lamp[1] is None else 1 - S(lamp[1], lamp[1] + .1, t)); pl = R["pa"] + (R["pb"] - R["pa"]) * k; fg = R["a"] + (R["b"] - R["a"]) * k; ph = 2 * np.pi * t * 2.9; bx, by, ro = 3 * np.sin(ph / 2), -11 * abs(np.sin(ph / 2 + .6)), .012 * np.sin(ph / 2)
        X, Y = v(t); acc = 0
        for j in range(5):                                                              # forward motion with shutter blur, faster near the lens
            z = sp * (t + j * .009) * near + .0; q = 1 / (1 + z); acc = acc + remap(pl, vp[0] + (X - vp[0]) * remap(q, X, Y, 1), vp[1] + (Y - vp[1]) * remap(q, X, Y, 1), cv2.INTER_LINEAR)
        cx, cy = 585, 1150; Xf = cx + (X - cx - bx) + ro * (Y - cy); Yf = cy + (Y - cy - by) - ro * (X - cx); al = remap(R["al"], Xf, Yf, 1)[..., None]; o = acc / 5 * (1 - al) + remap(fg, Xf, Yf) * al
        return stops(o[:, ::-1] if mirror else o, .25)
    return f


def room(n, A, B, dur, off=None, swap=None, sd=4, tor=None, n2=None):                   # 22 / 08a: the bare bulb; off = second at which it dies
    a = img(n); b = img(n2) if n2 else a; d = dep("22a" if n[:2] == "22" else n); v = View(d, A, B, dur, sd); P = person(d, .42 if n[:2] == "22" else .27, 380 if n[:2] == "22" else 250, 740 if n[:2] == "22" else 880, 440 if n[:2] == "22" else 670, 1100 if n[:2] == "22" else 1420, 610 if n[:2] == "22" else 900); cx = 550
    win = (blur(((a[..., 0] > a[..., 2] * 1.12) & (a[..., 0] > .12) & (YY < 1010) & (XX > 380)).astype(f32), 3))[..., None]; nt = lambda i: i * np.float32((.075, .05, .035)) + a * win * np.float32((.55, .42, .30)); na, nb = nt(a), nt(b)
    def f(t):
        i = a if swap is None or t < swap else b; k = 1 - .05 * (np.sin(t * 31) > .9) - .03 * (np.sin(t * 47) > .8); k = k if off is None else k * flick(t - off, False); night = na if i is a else nb; o = night + (i - night) * k; dx, dy = breathe(t, *P, cx, 900); X, Y = v(t); return remap(o, X + remap(dx, X, Y, 1), Y + remap(dy, X, Y, 1))
    return f


def city(A, B, dur, t0=.15, lamp=1.5, sd=5):                                           # 08b: same silhouette in the dark; the city lights up block by block, then the room
    b = img("08b"); d = dep("08b"); v = View(d, A, B, dur, sd, 4); P = person(d, .20, 250, 880, 670, 1420, 900); wn = blur(((d < .06) & (YY > 352) & (YY < 1150) & (XX > 190) & ~((XX > 950) & (YY > 800))).astype(f32), 4); hi = np.clip(b.max(2) - .035, 0, None); hi = np.clip(hi / .12, 0, 1) * wn; hi = blur(hi, 1.2)[..., None]
    r = np.random.default_rng(5); cell = cv2.resize(r.random((22, 30)).astype(f32), (W, H), interpolation=cv2.INTER_NEAREST) * .5 + (1 - XX / W) * .55; sky = b * wn[..., None] * .55 * (1 - hi); night = b * .030 + sky * .22
    def f(t):
        q = S(0, .10, t - t0 - cell * 1.15)[..., None]; k = flick(t - lamp); amb = .30 * S(t0, t0 + 1.3, t); o = night + sky * .55 * S(t0, t0 + 1.2, t) + b * hi * q * (1.25 + .1 * np.sin(t * 5 + cell * 40)[..., None]) * (1 - .2 * k); rest = b * (1 - np.clip(hi + 0, 0, 1)); o = o + rest * (k * .97 + amb * .10)
        dx, dy = breathe(t, *P, 565, 900); X, Y = v(t); return remap(o, X + remap(dx, X, Y, 1), Y + remap(dy, X, Y, 1))
    return f


def fin(o):
    o = np.clip(o, 0, None); o = np.where(o > .8, .8 + .2 * (1 - np.exp(-(o - .8) / .2)), o) ** (1 / 2.2); o = o + (o - blur(o, 1.6)) * .45; return (np.clip(o + rng.normal(0, .010, (H, W, 1)).astype(f32), 0, 1) * 255).astype(np.uint8)


C0 = (540, 960, 1.03)
SHOTS = {                                                                              # name: (clip id, seconds, function)
    "blackout": (9012101, 3.2, lambda D: workshop((540, 900, 1.03), (540, 880, 1.13), D)), "bench": (9012102, 1.8, lambda D: workshop((540, 800, 2.0), (545, 790, 2.15), D, False)), "vise": (9012103, 1.0, lambda D: workshop((330, 1040, 2.7), (345, 1035, 2.8), D, False, 7)), "boots": (9012104, 1.0, lambda D: workshop((540, 1500, 2.2), (540, 1490, 2.3), D, False, 8)),
    "home": (9012105, 2.2, lambda D: room("08a", (560, 960, 1.05), (560, 950, 1.14), D, off=1.55)), "bulb": (9012106, 1.0, lambda D: room("22a", (560, 420, 2.4), (560, 425, 2.5), D, sd=9)),
    "screen": (9012107, 2.4, lambda D: laptop((560, 960, 1.05), (590, 940, 1.16), D, on=.18)), "eyes": (9012108, 1.6, lambda D: laptop((640, 830, 2.7), (655, 835, 2.85), D)), "hands": (9012109, 1.4, lambda D: laptop((860, 1090, 2.7), (850, 1090, 2.8), D)), "dawn": (9012110, 2.6, lambda D: laptop((520, 760, 1.35), (560, 780, 1.45), D, dawn=(.1, 2.1), a=3)),
    "run1": (9012111, 1.0, lambda D: runner(C0, (560, 980, 1.08), D, lamp=(.18, None))), "run2": (9012112, .8, lambda D: runner((590, 900, 1.9), (590, 900, 2.0), D, True, None, 4)), "run3": (9012113, .8, lambda D: runner((560, 1300, 2.1), (565, 1290, 2.2), D, False, (.0, .3), 5, .45)), "run4": (9012114, .8, lambda D: runner((560, 1270, 2.3), (560, 1270, 2.4), D, True, (.05, None), 6, .45)), "run5": (9012115, .8, lambda D: runner((590, 760, 2.7), (590, 750, 2.9), D, False, None, 7)), "run6": (9012116, .8, lambda D: runner((560, 1050, 1.35), (560, 1050, 1.45), D, True, (.1, None), 8, .4)),
    "wardrobe": (9012117, 3.0, lambda D: room("22a", (500, 880, 1.06), (470, 830, 1.22), D, off=2.35, swap=.9, n2="22b")), "shirt": (9012118, 1.0, lambda D: room("22a", (240, 780, 2.6), (240, 780, 2.7), D, sd=6)), "suit": (9012119, 1.0, lambda D: room("22b", (240, 800, 2.4), (240, 790, 2.55), D, off=.55, sd=6)),
    "city": (9012120, 4.6, lambda D: city((560, 960, 1.05), (560, 930, 1.17), D))}
if __name__ == "__main__":
    n, OUT = sys.argv[1:3]; i, D, mk = SHOTS[n]; fr = mk(D)
    if "--at" in sys.argv: cv2.imwrite(OUT, np.hstack([cv2.resize(fin(fr(float(t))), (405, 720), interpolation=cv2.INTER_AREA) for t in sys.argv[sys.argv.index("--at") + 1].split(",")]), [1, 90]); sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for k in range(round(D * FPS)): p.stdin.write(fin(fr(k / FPS)).tobytes())
    p.stdin.close(); p.wait()
