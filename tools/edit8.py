"""ORVANE V8 editor (edit7 + cinema panel, title mask, narration/ambience track, mono looks). python edit8.py <spec.json> [--draft]  → /home/user/p02data/v7/renders/<id>.mp4
Differences vs edit4: NO automatic zoom (movement comes from the footage); 9:16 crop follows the subject with keyframes
(x: [[t,xc],…] as fraction of source width); speed ramps (speed: [v0,v1]) with frame blending; motion-matched transitions
(whip L/R/U/D, light leak flash, dip); per-shot exposure/white-balance match + film look; grain, halation; silent master.
shot = {clip:"A47"|id, in, beats, x, y?, zoom?, speed?, tr?, gain?, sat?, look?, flip?,
panel: height px (16:9 strip on black) or [h0,h1,t0,t1] to open/close it, py: panel centre, mask: {t,size,y,hold,cx,cy} footage inside the letters → push through}
spec.audio = wav path (mixed as is). Clip letters resolve through v7/sheets/<L>.json."""
import hashlib, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = Path("/home/user/p02data"); V = D / "v7"; FT = D / "fonts"; V8 = D / "v8"; VER = 1; OUT = V8 / "renders"; OUT.mkdir(exist_ok=True)
W, H, FPS = 1080, 1920, 30
cv2.setNumThreads(1)


def cid(c): return json.loads((V / "sheets" / f"{c[0]}.json").read_text())[int(c[1:])] if c[0].isalpha() else c


def interp(k, t):
    if not isinstance(k, list): return float(k)
    ts = [a for a, _ in k]; u = np.interp(t, ts, [b for _, b in k])
    for (a, va), (b, vb) in zip(k, k[1:]):
        if a <= t <= b and b > a: q = (t - a) / (b - a); q = q * q * (3 - 2 * q); u = va + (vb - va) * q
    return float(u)


def curve(p): return np.interp(np.linspace(0, 1, 1024), [a for a, _ in p], [b for _, b in p]).astype(np.float32)


# (tone curve, saturation, shadow tint BGR, highlight tint BGR, target mid)
LOOKS = {
    "noir": (curve([(0, 0), (.12, .055), (.4, .37), (.75, .80), (1, .98)]), .88, (.020, .004, -.010), (-.018, .004, .018), .22),
    "riviera": (curve([(0, .015), (.2, .17), (.5, .52), (.8, .85), (1, .985)]), 1.06, (.018, .010, -.014), (-.030, .006, .024), .44),
    "editorial": (curve([(0, .035), (.2, .165), (.5, .475), (.8, .80), (1, .95)]), .66, (-.004, .008, .004), (-.040, .008, .022), .36),
    "forge": (curve([(0, .0), (.15, .075), (.45, .41), (.78, .80), (1, .97)]), .74, (.024, .008, -.012), (-.030, .002, .026), .26),
    "dusk": (curve([(0, .012), (.15, .10), (.45, .40), (.78, .80), (1, .975)]), .90, (.030, .008, -.014), (-.034, .006, .030), .30),
    "mono": (curve([(0, .0), (.14, .06), (.45, .42), (.78, .83), (1, .985)]), 0.0, (.004, .001, -.002), (-.010, .001, .008), .27),
    "vault": (curve([(0, .0), (.15, .075), (.45, .40), (.78, .81), (1, .98)]), .52, (.022, .008, -.012), (-.050, .004, .034), .25),
    "gold": (curve([(0, .012), (.2, .16), (.5, .52), (.8, .85), (1, .985)]), 1.0, (.014, .004, -.006), (-.045, .008, .034), .40),
}


def grade(f, look, g, sat):
    c, s, sh, hi, _ = LOOKS[look]
    f = np.clip(f * g, 0, 1); f = c[(f * 1023).astype(np.int32)]
    y = (f @ np.array([.114, .587, .299], np.float32))[..., None]; f = y + (f - y) * (s * sat)
    f += (1 - y) ** 3 * np.array(sh, np.float32) + y ** 2 * np.array(hi, np.float32)
    small = cv2.resize(np.clip(f, 0, 1), (W // 8, H // 8), interpolation=cv2.INTER_AREA); hl = np.clip(small - .72, 0, 1) * 1.6    # halation
    f += cv2.resize(cv2.GaussianBlur(hl, (0, 0), 7), (W, H)) * np.array([.25, .42, .75], np.float32)
    return f


def load(clip, t0, dur):
    """decode source segment (native fps, max 1080 lines high)"""
    p = D / "footage" / f"sb_{cid(clip)}.mp4"
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", str(p)], capture_output=True, text=True).stdout)["streams"][0]
    a, b = map(int, j["r_frame_rate"].split("/")); fps = min(60, a / b); w, h = j["width"], j["height"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur + .25:.3f}", "-i", str(p), "-vf", f"fps={fps:.4f}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    n = len(r) // (w * h * 3)
    if n < 2: raise SystemExit(f"{clip}: no frames at {t0}")
    return np.frombuffer(r, np.uint8)[: n * w * h * 3].reshape(n, h, w, 3), fps


def blurdir(f, dx, dy, n):
    n = int(n) | 1
    if n < 3: return f
    k = np.zeros((n, n), np.float32)
    if dx: k[n // 2, :] = 1 / n
    else: k[:, n // 2] = 1 / n
    return cv2.filter2D(f, -1, k, borderType=cv2.BORDER_REFLECT)


def panel_h(s, t):
    p = s.get("panel")
    if not p: return H
    if not isinstance(p, list): return p
    q = np.clip((t - p[2]) / max(p[3] - p[2], .01), 0, 1); q = 1 - (1 - q) ** 4; return p[0] + (p[1] - p[0]) * q


def letters(m, k, nf):                              # alpha of the title mask; after "hold" s the camera pushes through the letters
    S = 2; im = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(str(FT / m.get("font", "Anton-Regular.ttf")), m["size"] * S); y = m["y"] * S
    for l in m["t"].split("\n"): d.text(((W * S - d.textlength(l, font=f)) / 2, y), l, font=f, fill=255); y += m["size"] * S * m.get("lead", 1.12)
    return np.asarray(im)


def kinetic(lines):
    """Narration typography: [{t,a,b,out,y,size,font?,key?:[words]}] → word sprites that rise into place when the voice says them."""
    out = []
    for L in lines:
        sz = L.get("size", 84); f = ImageFont.truetype(str(FT / L.get("font", "BodoniModa.ttf")), sz); m = ImageDraw.Draw(Image.new("L", (8, 8))); sp = m.textlength(" ", font=f) * 1.15; T = L["a"]; n = sum(len(w) + 1 for w in L["t"].split()); y = L["y"]
        for row in L["t"].split("\n"):
            ws = row.split(); wd = [m.textlength(w, font=f) for w in ws]; x = (W - sum(wd) - sp * (len(ws) - 1)) / 2
            for w, q in zip(ws, wd):
                im = Image.new("L", (int(q) + 24, int(sz * 1.6)), 0); ImageDraw.Draw(im).text((12, sz * .15), w, font=f, fill=255); key = w.strip(".,") in L.get("key", [])
                out.append((np.asarray(im, np.float32)[..., None] / 255, int(x) - 12, int(y), T, L["out"], np.float32((.42, .70, .87) if key else (.90, .937, .957)))); T += (L["b"] - L["a"]) * (len(w) + 1) / n; x += q + sp
            y += sz * 1.22
    return out


def kin_draw(f, K, T):
    for a, x, y, t0, t1, c in K:
        if not t0 - .06 <= T < t1: continue
        q = min(1, (T - t0 + .06) / .22); q = 1 - (1 - q) ** 3; o = q * min(1, (t1 - T) / .12); yy = y + int(round((1 - q) * 22)); h, w = a.shape[:2]
        x0, x1 = max(x, 0), min(x + w, W); r = f[yy:yy + h, x0:x1]; al = a[:r.shape[0], x0 - x:x1 - x] * o; f[yy:yy + h, x0:x1] = r * (1 - al) + c * al
    return f


def shot(a):
    i, s, nf, spec, nxt = a; dur = nf / FPS; sp = s.get("speed", 1); v0, v1 = sp if isinstance(sp, list) else (sp, sp)
    src, fps = load(s["clip"], s["in"], dur * max((v0 + v1) / 2, .1) + .1); n, h, w = src.shape[:3]
    look = s.get("look", spec["look"]); m = src[n // 2][::8, ::8].mean() / 255
    g = float(np.clip((LOOKS[look][4] / max(m, .03)) ** .4, .72 if look in ("noir", "mono", "vault", "dusk") else .94, 1.5)) * s.get("gain", 1)
    out = V / "tmp" / spec["id"]; out.mkdir(parents=True, exist_ok=True); fn = out / f"{i:02d}.mp4"
    key = hashlib.md5(json.dumps([s, nf, spec["look"], nxt.get("tr") if nxt else None, spec.get("kinetic"), cid(s["clip"]), VER], sort_keys=True).encode()).hexdigest(); kf = fn.with_suffix(".key")
    if fn.exists() and kf.exists() and kf.read_text() == key: return fn
    kf.unlink(missing_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(fn)], stdin=subprocess.PIPE)
    tin, tout = s.get("tr"), nxt.get("tr") if nxt else None; TN = 4; KN = kinetic(spec["kinetic"]) if spec.get("kinetic") else None; MK = letters(s["mask"], 0, nf) if s.get("mask") else None
    for k in range(nf):
        t = k / FPS; u = t / dur; ts = t * v0 + (v1 - v0) * t * t / (2 * dur); fi = min(ts * fps, n - 1.001); a0 = int(fi); q = fi - a0
        f = src[a0].astype(np.float32)
        if q > .02 and v0 < 1 or max(v0, v1) > 1.3: f = f * (1 - q) + src[min(a0 + 1, n - 1)].astype(np.float32) * q
        PH = panel_h(s, t); z = interp(s.get("zoom", 1), u); ch = h / z; cw = ch * W / PH
        if cw > w: cw = w; ch = w * PH / W
        x = np.clip(interp(s.get("x", .5), u) * w - cw / 2, 0, w - cw); y = np.clip(interp(s.get("y", .5), u) * h - ch / 2, 0, h - ch)
        off = [0, 0]; bl = 0; dirn = None                  # whip: the frame slides and blurs in the direction of the move, out → in
        if tout and tout[:4] == "whip" and k >= nf - TN: e = (k - (nf - TN) + 1) / TN; dirn, bl, amt = tout[4], 150 * e * e, .16 * e * e
        if tin and tin[:4] == "whip" and k < TN: e = 1 - k / TN; dirn, bl, amt = tin[4], 150 * e * e, -.16 * e * e
        if dirn:
            sg = {"L": (1, 0), "R": (-1, 0), "U": (0, 1), "D": (0, -1)}[dirn]; x = np.clip(x + sg[0] * amt * cw, 0, w - cw); y = np.clip(y + sg[1] * amt * ch, 0, h - ch)
        py = s.get("py", H / 2) * (1 - (PH / H) ** 2) + H / 2 * (PH / H) ** 2; oy = py - PH / 2; M = np.float32([[W / cw, 0, -x * W / cw], [0, PH / ch, oy - y * PH / ch]])
        if s.get("flip"): M = np.float32([[-W / cw, 0, W + x * W / cw], [0, PH / ch, oy - y * PH / ch]])
        f = cv2.warpAffine(f / 255, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if h < 1200 * z: f = np.clip(f + .35 * (f - cv2.GaussianBlur(f, (0, 0), 1.6)), 0, 1)
        if dirn: f = blurdir(f, *[abs(v) for v in {"L": (1, 0), "R": (1, 0), "U": (0, 1), "D": (0, 1)}[dirn]], bl)
        f = grade(np.clip(f, 0, 1), look, g, s.get("sat", 1))
        if tin == "leak" and k < 7: e = (1 - k / 7) ** 2; gx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]; f = f + e * (1.1 - gx) * np.array([.25, .55, 1.0], np.float32)
        if tin == "flash" and k < 4: f = f + .55 * (1 - k / 4) ** 2
        if tin == "dip" and k < 6: f = f * (k / 6)
        if tout == "dip" and k >= nf - 6: f = f * ((nf - 1 - k) / 6)
        if PH < H - 1: a_, b_ = int(round(oy)), int(round(oy + PH)); f[:max(a_, 0)] = 0; f[max(b_, 0):] = 0
        if MK is not None:
            m = s["mask"]; q = max(0, (t - m["hold"]) / max(dur - m["hold"], .01)); zz = np.exp(4.6 * q ** 1.6) * (1 + .05 * t / dur); cx, cy = m["cx"] * 2, m["cy"] * 2
            A_ = cv2.warpAffine(MK, np.float32([[zz / 2, 0, m["cx"] - cx * zz / 2], [0, zz / 2, m["cy"] - cy * zz / 2]]), (W, H), flags=cv2.INTER_AREA if zz < 2 else cv2.INTER_LINEAR); al = A_.astype(np.float32)[..., None] / 255; bo = 1 + (m.get('boost', 1.12) - 1) * max(0, 1 - q * 1.6); f = np.clip(f * bo, 0, 1) * al
        if spec.get("kinetic"): f = kin_draw(f, KN, s["_t0"] + t)
        enc.stdin.write((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    enc.stdin.close(); assert enc.wait() == 0; kf.write_text(key); return fn


def text_png(x, p):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh = Image.new("L", (W, H), 0); st = x.get("style", "caps")
    fn, sz, tr, col = {"caps": ("Montserrat.ttf", 40, .34, (244, 239, 230)), "mark": ("BodoniModa.ttf", 34, .42, (244, 239, 230)), "serif": ("BodoniModa.ttf", 84, .02, (244, 239, 230)), "big": ("Anton-Regular.ttf", 190, .01, (244, 239, 230)), "ital": ("CormorantGaramond.ttf", 74, .0, (244, 239, 230)), "gold": ("BodoniModa.ttf", 120, .02, (226, 190, 122)), "num": ("Montserrat.ttf", 60, .02, (170, 165, 155))}[st]
    sz = x.get("size", sz); f = ImageFont.truetype(str(FT / fn), sz); d = ImageDraw.Draw(im); ds = ImageDraw.Draw(sh); y = x.get("y", 930)
    if st == "caps":
        try: f.set_variation_by_axes([500])
        except Exception: pass
    for line in x["t"].split("\n"):
        ws = [d.textlength(c, font=f) for c in line]; tw = sum(ws) + sz * tr * (len(line) - 1); px = (W - tw) / 2
        for c, w in zip(line, ws): d.text((px, y), c, font=f, fill=col + (255,)); ds.text((px, y + 2), c, font=f, fill=170); px += w + sz * tr
        if x.get("line"): d.line([(W / 2 - tw * .18, y + sz * 1.75), (W / 2 + tw * .18, y + sz * 1.75)], fill=(214, 178, 106, 255), width=2)
        y += sz * x.get("lead", 1.25)
    from PIL import ImageFilter
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b.putalpha(sh.filter(ImageFilter.GaussianBlur(14))); b.alpha_composite(im); b.save(p)


def build(sp, draft=False):
    spec = json.loads(Path(sp).read_text()); fb = FPS * 60 / spec["bpm"]; pos = 0; jobs = []; edl = []
    S = spec["shots"]; assert len({cid(s["clip"]) for s in S}) == len(S), "repeated clip"
    for i, s in enumerate(S):
        a, b = round(pos * fb), round((pos + s["beats"]) * fb); s["_t0"] = a / FPS; jobs.append((i, s, b - a, spec, S[i + 1] if i + 1 < len(S) else None)); pos += s["beats"]; edl.append({**s, "id": cid(s["clip"]), "t0": round(a / FPS, 3), "t1": round(b / FPS, 3)})
    total = round(pos * fb) / FPS
    with ThreadPoolExecutor(spec.get("threads", 3)) as ex: files = list(ex.map(shot, jobs))
    tmp = V / "tmp" / spec["id"]; (tmp / "l.txt").write_text("".join(f"file '{f}'\n" for f in files))
    inp = ["-f", "concat", "-safe", "0", "-i", str(tmp / "l.txt")]; fc = [f"[0:v]noise=alls=5:allf=t,vignette={'PI/6.5' if spec["look"] in ("noir", "forge", "mono", "vault") else 'PI/10'}[v0]"]; last = "v0"
    for k, x in enumerate(spec.get("texts", [])):
        p = tmp / f"t{k}.png"; text_png(x, p); inp += ["-loop", "1", "-t", f"{total}", "-i", str(p)]; fi, fo = x.get("fi", .25), x.get("fo", .2)
        fc.append(f"[{k+1}:v]format=rgba,{'' if x['t0'] < 0 else f'''fade=in:st={x['t0']}:d={fi}:alpha=1,'''}fade=out:st={x['t1']-fo}:d={fo}:alpha=1[t{k}];[{last}][t{k}]overlay=0:0:enable='between(t,{x['t0']},{x['t1']})'[v{k+1}]"); last = f"v{k+1}"
    na = len(spec.get("texts", [])) + 1; out = OUT / f"{spec['id']}.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *inp, *(["-i", spec["audio"]] if spec.get("audio") else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]), "-filter_complex", ";".join(fc) + f";[{last}]setsar=1,format=yuv420p[o]", "-map", "[o]", "-map", f"{na}:a", *(["-af", "apad", "-ar", "48000", "-ac", "2"] if spec.get("audio") else []), "-t", f"{total}", "-r", str(FPS), "-c:v", "libx264", "-crf", "21" if draft else "19", "-maxrate", "20M", "-bufsize", "30M", "-preset", "veryfast" if draft else "medium", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-1500:])
    q = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,sample_aspect_ratio,nb_frames", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip()
    assert q.startswith(f"{W},{H},1:1"), q
    Path(sp).with_suffix(".edl.json").write_text(json.dumps({"id": spec["id"], "bpm": spec["bpm"], "duration": total, "shots": edl, "texts": spec.get("texts", [])}, indent=1, ensure_ascii=False))
    n = max(1, int(total * 30 / 24)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-vf", f"fps=2,scale=180:-1,tile=10x4", "-frames:v", "1", str(OUT / f"{spec['id']}_sheet.jpg")])
    print(out, total, len(S), "shots", q)


if __name__ == "__main__": build(sys.argv[1], "--draft" in sys.argv)
