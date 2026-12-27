"""Project 02 phase 2 editor — beat-synced, full-frame 9:16 luxury edits (no letterbox, no explainer graphics).
1) analyse(): every clip sampled at 4 fps (luma, saturation, warmth, sharpness, motion, horizontal saliency) → cache.
2) choose(): per slot (context/emotion tags) picks the best unused clip and in-point; continuity = palette/exposure
   distance to the previous shot + scale alternation (wide/close) + motion contrast; never the same source twice.
3) cut lengths follow the music grid (bars/beats from house.py) — frame-exact, no drift.
4) camera: subtle push / pull / drift chosen so no two consecutive shots move the same way; smart crop on saliency.
5) grade per film look + per-shot exposure matching; minimal serif text; flash/punch only at section changes.
python edit2.py <film.json>      (film spec in scripts/v2/*.json)"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path("/home/user/Vicecrypta-/projects/p02")
FOOT = ROOT / "footage"
CACHE = ROOT / "v2" / "analysis"
WORK = ROOT / "v2" / "work"
FONTS = ROOT / "fonts"
FPS = 30
W, H = 1080, 1920


def sh(cmd):
    r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-1500:])
    return r.stdout


def probe(f):
    o = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(f)]))
    s = o["streams"][0]
    n, d = map(int, s["r_frame_rate"].split("/"))
    return s["width"], s["height"], n / d, float(o["format"]["duration"])


def analyse(name):
    CACHE.mkdir(parents=True, exist_ok=True)
    c = CACHE / f"{name}.json"
    if c.exists():
        return json.loads(c.read_text())
    f = FOOT / f"{name}.mp4"
    w, h, fps, dur = probe(f)
    sw, shh = (96, 54) if w >= h else (54, 96)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"fps=4,scale={sw}:{shh}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, shh, sw, 3).astype(np.float32) / 255
    lum = fr.mean(3)
    mx, mn = fr.max(3), fr.min(3)
    sat = ((mx - mn) / (mx + 1e-4)).mean((1, 2))
    warm = (fr[..., 0] - fr[..., 2]).mean((1, 2))
    gy, gx = np.gradient(lum, axis=(1, 2))
    sharp = (gx ** 2 + gy ** 2).mean((1, 2)) * 1000
    mot = np.r_[0, np.abs(np.diff(lum, axis=0)).mean((1, 2))] * 100
    col = (np.abs(gx) + np.abs(gy)).mean((0, 1))
    if len(lum) > 1:
        col = col + np.abs(np.diff(lum, axis=0)).mean((0, 1)) * 2
    xs = np.linspace(0, 1, len(col))
    sal_x = float((col * xs).sum() / col.sum())
    res = {"name": name, "w": w, "h": h, "fps": fps, "dur": dur, "t": (np.arange(len(lum)) / 4).tolist(),
           "lum": lum.mean((1, 2)).tolist(), "sat": sat.tolist(), "warm": warm.tolist(), "sharp": sharp.tolist(), "mot": mot.tolist(),
           "sal_x": sal_x, "palette": fr.mean((0, 1, 2)).tolist()}
    c.write_text(json.dumps(res))
    return res


def window_score(a, need, prefer_motion=0.5):
    """best in-point for `need` seconds: sharp, bright enough, motion close to the preference, away from clip edges"""
    t = np.array(a["t"])
    best, bt = -1e9, 0.3
    for i, t0 in enumerate(t):
        if t0 < 0.3 or t0 + need > a["dur"] - 0.25:
            continue
        sl = slice(i, i + max(1, int(need * 4)))
        sh_ = np.mean(a["sharp"][sl])
        lm = np.mean(a["lum"][sl])
        mo = np.mean(a["mot"][sl])
        s = math.log1p(sh_) - abs(lm - 0.45) * 2 - abs(mo / 3 - prefer_motion) * 0.6 - (1.5 if lm < 0.28 else 0) - (1.5 if lm > 0.72 else 0)
        if s > best:
            best, bt = s, float(t0)
    if best == -1e9:  # clip shorter than needed: use start and slow it down a little
        bt = 0.1
    return best, bt


SAME_ID = {}
for _l in open(Path(__file__).resolve().parents[1] / "licenses.tsv"):
    _c = _l.split("\t")
    if _c[0].startswith("footage/") and len(_c) > 1:
        import re as _re
        _m = _re.search(r"-(\d+)/?$", _c[1].strip())
        if _m:
            SAME_ID[_c[0][8:-4]] = _m.group(1)


def choose(slots, durations, used):
    plan, prev, used_pal = [], None, []
    for slot, need in zip(slots, durations):
        cands = []
        pool = [n for n in slot["clips"] if n not in used and (FOOT / f"{n}.mp4").exists()]
        if not pool and slot.get("_alt"):  # borrow unused clips from sibling roles before reusing one
            pool = [n for n in slot["_alt"] if n not in used and (FOOT / f"{n}.mp4").exists()]
        if not pool:  # every candidate already used: allow a reuse (other in-point), never the previous shot's clip
            pool = [n for n in slot["clips"] if (FOOT / f"{n}.mp4").exists() and (not prev or n != prev["name"])]
        for name in pool:
            a = analyse(name)
            src_need = need * slot.get("speed", 1.0)
            sc, t0 = window_score(a, src_need, slot.get("motion", 0.5))
            if name in used:
                sc -= 2.0
                t0 = min(max(0.1, a["dur"] - src_need - 0.3), t0 + src_need + 0.5) if a["dur"] > 2 * src_need + 1 else t0
            k0 = int(t0 * 4)
            sc += slot.get("sat_w", 0) * float(np.mean(a["sat"][k0:k0 + max(1, int(src_need * 4))]))
            hi_res = 1.0 if (a["h"] >= 2160 or a["h"] > a["w"]) else -0.8
            cont = 0.0
            if prev:
                cont -= np.abs(np.array(a["palette"]) - np.array(prev["a"]["palette"])).sum() * 3 * slot.get("continuity", 1.0)
                if slot.get("scale") and slot["scale"] == prev["slot"].get("scale"):
                    cont -= 0.3
            twins = [u for u in used_pal if np.abs(np.array(a["palette"]) - u).sum() < 0.035]
            cont -= 1.5 * len(twins)  # same shoot / near-identical framing already used
            short = -3 if a["dur"] - 0.4 < src_need else 0
            cands.append((sc + hi_res + cont + short, name, t0, a))
        if not cands:
            raise SystemExit(f"no clip left for slot {slot.get('role')}")
        cands.sort(key=lambda c: -c[0])
        _, name, t0, a = cands[0]
        used.add(name)
        used.update(n for n, i in SAME_ID.items() if i == SAME_ID.get(name))
        used_pal.append(np.array(a["palette"]))
        prev = {"a": a, "slot": slot, "name": name}
        plan.append({"slot": slot, "clip": name, "in": t0, "dur": need, "a": a})
    return plan


MOVES = ["push", "drift_l", "pull", "drift_r", "static", "push"]


def shot_filter(p, move, look, expo_gain, flash_in=False, punch=False):
    a, d = p["a"], p["dur"]
    speed = p["slot"].get("speed", 1.0)
    w, h = a["w"], a["h"]
    s0 = max(W / w, H / h)
    zoom0 = {"push": 1.04, "pull": 1.12, "drift_l": 1.10, "drift_r": 1.10, "static": 1.05}[move]
    zoom1 = {"push": 1.12, "pull": 1.04, "drift_l": 1.10, "drift_r": 1.10, "static": 1.06}[move]
    if punch:
        zexpr = f"({zoom0}+({zoom1}-{zoom0})*t/{d})*(1+0.10*exp(-t*14))"
    else:
        zexpr = f"({zoom0}+({zoom1}-{zoom0})*t/{d})"
    sw, shh = f"trunc({w}*{s0:.5f}*{zexpr}/2)*2", f"trunc({h}*{s0:.5f}*{zexpr}/2)*2"
    cx = min(max(p["slot"].get("x", a["sal_x"]), 0.2), 0.8)
    if move == "drift_l":
        xexpr = f"(iw-{W})*({cx}+0.10-0.20*t/{d})"
    elif move == "drift_r":
        xexpr = f"(iw-{W})*({cx}-0.10+0.20*t/{d})"
    else:
        xexpr = f"(iw-{W})*{cx}"
    xexpr = f"max(0,min(iw-{W},{xexpr}))"
    g = LOOKS[look]
    vf = [f"setpts=(PTS-STARTPTS)/{speed}", f"fps={FPS}", f"scale=w='{sw}':h='{shh}':eval=frame:flags=bicubic",
          f"crop={W}:{H}:x='{xexpr}':y='(ih-{H})/2'", f"exposure=exposure={expo_gain:.3f}", g, "format=yuv420p"]
    if flash_in:
        vf.insert(-1, "fade=t=in:st=0:d=0.17:color=white")
    return ",".join(vf)


LOOKS = {
    # premium campaign grades (FFmpeg only): clean whites, rich but natural colour, gentle S-curve, fine grain
    "riviera": "colortemperature=temperature=6000:mix=0.35,vibrance=intensity=0.18,curves=all='0/0.02 0.25/0.22 0.5/0.52 0.78/0.82 1/0.98',colorbalance=bs=0.04:rh=0.03,unsharp=5:5:0.35,noise=alls=3:allf=t",
    "alpine": "colortemperature=temperature=6800:mix=0.25,vibrance=intensity=0.12,curves=all='0/0.03 0.3/0.28 0.6/0.64 1/0.99',colorbalance=rh=0.04:gh=0.01,unsharp=5:5:0.35,noise=alls=3:allf=t",
    "garage": "colortemperature=temperature=5200:mix=0.3,vibrance=intensity=0.10,curves=all='0/0.0 0.25/0.18 0.55/0.56 0.85/0.88 1/0.97',colorbalance=bs=0.06:gs=0.02:rh=0.06,unsharp=5:5:0.4,noise=alls=4:allf=t",
    "ibiza": "colortemperature=temperature=5400:mix=0.45,vibrance=intensity=0.25,curves=all='0/0.03 0.3/0.29 0.6/0.65 1/0.98',colorbalance=rh=0.05:rm=0.02:bs=0.03,unsharp=5:5:0.3,noise=alls=3:allf=t",
    "residence": "colortemperature=temperature=5800:mix=0.25,vibrance=intensity=0.06,curves=all='0/0.04 0.3/0.29 0.6/0.62 1/0.96',colorbalance=rh=0.03:bs=0.02,unsharp=5:5:0.3,noise=alls=3:allf=t",
    "effort": "eq=saturation=0.55:contrast=1.08,colortemperature=temperature=7600:mix=0.3,curves=all='0/0.02 0.3/0.24 0.7/0.72 1/0.95',unsharp=5:5:0.4,noise=alls=6:allf=t",
}


def drawtext(t, t0, t1, size=64, y=1400, font="CormorantGaramond.ttf", spacing=True, color="F6F1E7", alpha=1.0):
    txt = " ".join(t) if spacing else t
    txt = txt.replace("'", "\u2019").replace(":", "\\:").replace(",", "\\,")
    fa = f"if(lt(t,{t0}),0,if(lt(t,{t0 + 0.35}),(t-{t0})/0.35,if(lt(t,{t1 - 0.35}),1,if(lt(t,{t1}),({t1}-t)/0.35,0))))*{alpha}"
    return (f"drawtext=fontfile={FONTS / font}:text='{txt}':fontsize={size}:fontcolor=0x{color}:x=(w-text_w)/2:y={y}:"
            f"alpha='{fa}':shadowcolor=black@0.45:shadowx=0:shadowy=3")


def build(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    fid = spec["id"]
    wd = WORK / fid
    wd.mkdir(parents=True, exist_ok=True)
    mj = json.loads(Path(spec["music"]).with_suffix(".json").read_text())
    beat = mj["beat"]
    # cut grid: list of shot lengths in beats → frame-exact boundaries
    beats_list = [b for sec in spec["sections"] for b in [sec["cut"]] * sec["shots"]]
    bounds = [0]
    acc = 0.0
    for b in beats_list:
        acc += b * beat
        bounds.append(round(acc * FPS))
    durs = [(bounds[i + 1] - bounds[i]) / FPS for i in range(len(beats_list))]
    slots = []
    for sec in spec["sections"]:
        for k in range(sec["shots"]):
            sl = spec["slots"][sec["slots"][k % len(sec["slots"])]]
            alt = [c for r in sl.get("alt", []) for c in spec["slots"][r]["clips"]]
            slots.append(sl | {"section": sec["name"], "_alt": alt})
    plan = choose(slots, durs, set())
    # exposure matching: bring each shot's mean luma toward the film target
    tgt = spec.get("target_luma", 0.46)
    files = []
    prev_move = None
    rng = np.random.default_rng(sum(map(ord, fid)))
    sec_starts = set()
    i = 0
    for sec in spec["sections"]:
        sec_starts.add(i)
        i += sec["shots"]
    for i, p in enumerate(plan):
        a = p["a"]
        k0 = int(p["in"] * 4)
        lm = float(np.mean(a["lum"][k0:k0 + max(1, int(p["dur"] * 4))]))
        gain = float(np.clip(math.log2(max(tgt, 0.05) / max(lm, 0.05)) * 0.6, -0.5, 0.6))
        opts = [m for m in ("static", "push", "pull", "drift_l", "drift_r") if m != prev_move and not (m.startswith("drift") and str(prev_move).startswith("drift"))]
        wts = np.array([{"static": .3, "push": .3, "pull": .2, "drift_l": .15, "drift_r": .15}[m] for m in opts])
        move = p["slot"].get("move") or str(rng.choice(opts, p=wts / wts.sum()))
        prev_move = move
        look = p["slot"].get("look", spec["look"])
        sec_of = {}
        flash = i in sec_starts and i > 0 and any(sec.get("flash") for sec in spec["sections"] if sec["name"] == p["slot"]["section"]) and p["slot"].get("flash", True)
        punch = i in sec_starts and i > 0
        vf = shot_filter(p, move, look, gain, flash, punch)
        out = wd / f"s{i:02d}.mp4"
        nfr = bounds[i + 1] - bounds[i]
        src_len = p["dur"] * p["slot"].get("speed", 1.0) + 0.5
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{p['in']:.3f}", "-t", f"{src_len:.3f}", "-i", str(FOOT / f"{p['clip']}.mp4"), "-vf", vf,
            "-frames:v", str(nfr), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-r", str(FPS), str(out)])
        files.append(out)
        p["move"], p["gain"], p["frames"] = move, round(gain, 3), nfr
    (wd / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
    total = bounds[-1] / FPS
    # global pass: text + vignette + label + end fade
    texts = [drawtext(**t) for t in spec.get("texts", [])]
    post = ["vignette=angle=PI/5:mode=forward"] + texts + [f"fade=t=out:st={total - 0.5:.3f}:d=0.5"]
    out = ROOT / "renders" / "v2" / f"{fid}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    grad = ROOT / "v2" / "grad.png"  # soft bottom gradient so serif text reads on snow/sky without boxes
    if not grad.exists():
        from PIL import Image
        g = np.zeros((H, W, 4), np.uint8)
        g[..., 3] = (np.clip((np.arange(H) - 1050) / (H - 1050), 0, 1) ** 1.6 * 0.42 * 255).astype(np.uint8)[:, None]
        Image.fromarray(g).save(grad)
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(wd / "list.txt"), "-i", spec["music"], "-loop", "1", "-i", str(grad),
        "-filter_complex", f"[0:v][2:v]overlay=0:0:shortest=1[g];[g]{','.join(post)}[v];[1:a]atrim=0:{total:.3f},afade=t=out:st={total - 1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.0:LRA=9[a]",
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
        "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)])
    log = [{"shot": i, "section": p["slot"]["section"], "role": p["slot"].get("role"), "clip": p["clip"], "in": round(p["in"], 2),
            "dur": round(p["dur"], 3), "move": p["move"], "exposure": p["gain"]} for i, p in enumerate(plan)]
    (ROOT / "renders" / "v2" / f"{fid}.edl.json").write_text(json.dumps({"id": fid, "music": spec["music"], "bpm": mj["bpm"], "duration": total, "shots": log}, indent=1))
    return out, total, log


if __name__ == "__main__":
    o, t, log = build(sys.argv[1])
    print(o, round(t, 2), len(log), "shots")
