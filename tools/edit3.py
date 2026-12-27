"""Project 02 v3 editor. Builds on edit2 (analysis, camera moves, exposure matching) and adds:
- SEMANTIC selection: each slot is described in words; CLIP scores every 0.5 s of every candidate clip, the in-point is
  the window that best matches the description AND is sharp/well exposed; continuity + no same-shoot repeats.
- MUSIC-AWARE cuts: section lengths come from the music plan (bars), so the drop always lands on a cut.
- GRADE: our own 3D LUT per film (tools/lut.py) + exposure match + soft highlight bloom + fine grain.
- LOOP ending: the last shot is the hook clip ending exactly where the film starts, so a replay feels continuous.
python edit3.py <spec.json>"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import edit2 as E  # noqa: E402
import semantic as SEM  # noqa: E402

ROOT = E.ROOT
LUTS = ROOT / "luts"
FPS, W, H = E.FPS, E.W, E.H
for lk in ("riviera3", "alpine3", "garage3", "medsun3"):
    E.LOOKS[lk] = f"lut3d=file={LUTS / (lk + '.cube')}:interp=tetrahedral,unsharp=5:5:0.3,noise=alls=3:allf=t"


SHARP_MIN = 0.35


def choose(slots, durs, pool_all, used=None):
    used = used or set()
    plan, prev, used_pal = [], None, []
    for slot, need in zip(slots, durs):
        pool = [n for n in (slot.get("clips") or pool_all) if (E.FOOT / f"{n}.mp4").exists()]
        best = None
        for name in pool:
            if name in used and not slot.get("reuse_ok"):
                continue
            a = E.analyse(name)
            sp = slot.get("speed", 1.0)
            src = need * sp
            if a["dur"] - 0.4 < src:
                continue
            sem = SEM.score(name, slot["prompt"], slot.get("neg"))
            # window search on a 0.5 s grid: semantic + quality
            best_w, best_t = -1e9, 0.3
            nwin = max(1, int(src * 2))
            for k in range(1, max(2, len(sem) - nwin)):
                t0 = k / 2
                if t0 + src > a["dur"] - 0.25:
                    break
                s_sem = float(np.mean(sem[k:k + nwin]))
                q0 = int(t0 * 4)
                q = slice(q0, q0 + max(1, int(src * 4)))
                lm = float(np.mean(a["lum"][q]))
                shp = float(np.mean(a["sharp"][q]))
                mo = float(np.mean(a["mot"][q]))
                qual = math.log1p(shp) * 0.25 - abs(lm - 0.47) * 1.2 - (4.0 if lm > 0.68 else 0) - (3.0 if lm < 0.2 else 0) - (3.0 if float(np.min(a['sharp'][q])) < SHARP_MIN else 0) - abs(mo / 3 - slot.get("motion", 0.5)) * 0.3
                w = s_sem * 12 + qual
                if w > best_w:
                    best_w, best_t = w, t0
            res = 0.6 if (a["h"] >= 2160 or a["h"] > a["w"]) else -0.5
            cont = 0.0
            if prev:
                cont -= np.abs(np.array(a["palette"]) - np.array(prev["a"]["palette"])).sum() * 1.5
            cont -= 2.0 * sum(np.abs(np.array(a["palette"]) - u).sum() < 0.035 for u in used_pal)
            total = best_w + res + cont + (-3 if name in used else 0)
            if best is None or total > best[0]:
                best = (total, name, best_t, a)
        if best is None:
            raise SystemExit(f"no clip for slot {slot.get('prompt')}")
        _, name, t0, a = best
        used.add(name)
        used.update(n for n, i in E.SAME_ID.items() if i == E.SAME_ID.get(name))
        used_pal.append(np.array(a["palette"]))
        prev = {"a": a}
        plan.append({"slot": slot, "clip": name, "in": t0, "dur": need, "a": a})
    return plan


def build(spec_path):
    spec = json.loads(Path(spec_path).read_text())
    fid = spec["id"]
    wd = ROOT / "v3" / "work" / fid
    wd.mkdir(parents=True, exist_ok=True)
    mj = json.loads(Path(spec["music"]).with_suffix(".json").read_text())
    beat, bar = mj["beat"], mj["bar"]
    # cut grid from the music plan: each section in spec has bars + beats-per-cut
    lens = []
    slots = []
    for sec in spec["sections"]:
        nb = sec["bars"] * 4
        n = int(nb / sec["cut"])
        lens += [sec["cut"]] * n
        for k in range(n):
            s = dict(spec["slots"][sec["slots"][k % len(sec["slots"])]])
            s["section"] = sec["name"]
            slots.append(s)
    bounds = [0]
    acc = 0.0
    for b in lens:
        acc += b * beat
        bounds.append(round(acc * FPS))
    durs = [(bounds[i + 1] - bounds[i]) / FPS for i in range(len(lens))]
    pool = spec.get("pool")
    loop = spec.get("loop", True)
    plan = choose(slots[:-1] if loop else slots, durs[:-1] if loop else durs, pool)
    if loop:  # last shot = hook clip, ending where the hook starts (seamless replay)
        h = plan[0]
        d = durs[-1]
        t_end = h["in"]
        q0, q1 = int(max(0, t_end - d) * 4), max(int(max(0, t_end - d) * 4) + 1, int(t_end * 4))
        lw = float(np.max(h["a"]["lum"][q0:q1])) if q1 > q0 else 1.0
        if t_end - d >= 0.2 and 0.2 < lw < 0.66:
            plan.append({"slot": dict(h["slot"], section="loop", move="static"), "clip": h["clip"], "in": t_end - d, "dur": d, "a": h["a"]})
        else:
            plan += choose([slots[-1]], [durs[-1]], pool, used={p["clip"] for p in plan})
    tgt = spec.get("target_luma", 0.47)
    rng = np.random.default_rng(sum(map(ord, fid)) + 3)
    files, prev_move = [], None
    sec_first = {i for i in range(len(plan)) if i == 0 or plan[i]["slot"]["section"] != plan[i - 1]["slot"]["section"]}
    for i, p in enumerate(plan):
        a = p["a"]
        k0 = int(p["in"] * 4)
        lm = float(np.mean(a["lum"][k0:k0 + max(1, int(p["dur"] * 4))]))
        gain = float(np.clip(math.log2(max(tgt, 0.05) / max(lm, 0.05)) * 0.6, -0.5, 0.6))
        if p["slot"].get("move"):
            move = p["slot"]["move"]
        else:
            opts = [m for m in ("static", "push", "pull", "drift_l", "drift_r") if m != prev_move and not (m.startswith("drift") and str(prev_move).startswith("drift"))]
            wts = np.array([{"static": .3, "push": .3, "pull": .2, "drift_l": .1, "drift_r": .1}[m] for m in opts])
            move = str(rng.choice(opts, p=wts / wts.sum()))
        if p["slot"]["section"] == "loop":
            move = "static"
        prev_move = move
        punch = i in sec_first and i > 0 and p["slot"]["section"] in spec.get("punch_sections", ["drop"])
        vf = E.shot_filter(p, move, spec["look"], gain, False, punch)
        out = wd / f"s{i:02d}.mp4"
        nfr = bounds[i + 1] - bounds[i]
        E.sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{p['in']:.3f}", "-t", f"{p['dur'] * p['slot'].get('speed', 1.0) + 0.5:.3f}", "-i",
              str(E.FOOT / f"{p['clip']}.mp4"), "-vf", vf, "-frames:v", str(nfr), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "14",
              "-r", str(FPS), str(out)])
        files.append(out)
        p["move"], p["gain"] = move, round(gain, 3)
    (wd / "list.txt").write_text("".join(f"file '{f}'\n" for f in files))
    total = bounds[-1] / FPS
    texts = [E.drawtext(**t) for t in spec.get("texts", [])]
    vchain = ("[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.66/0 1/0.9',gblur=sigma=28[g];[a][g]blend=all_mode=screen:all_opacity=0.12,"
              "format=yuv420p,vignette=angle=PI/6" + ("," + ",".join(texts) if texts else "") + "[v]")
    out = ROOT / "renders" / "v3" / f"{fid}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    E.sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(wd / "list.txt"), "-i", spec["music"],
          "-filter_complex", vchain + f";[1:a]atrim=0:{total:.3f},afade=t=out:st={total - 0.25:.3f}:d=0.25,loudnorm=I=-14:TP=-1.0:LRA=9[a]",
          "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
          "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)])
    edl = [{"shot": i, "section": p["slot"]["section"], "prompt": p["slot"].get("prompt"), "clip": p["clip"], "in": round(p["in"], 2),
            "dur": round(p["dur"], 3), "move": p["move"], "exposure": p["gain"]} for i, p in enumerate(plan)]
    meta = {"id": fid, "title": spec.get("title"), "music": spec["music"], "music_meta": mj, "duration": total, "look": spec["look"], "shots": edl}
    (out.with_suffix(".edl.json")).write_text(json.dumps(meta, indent=1))
    return out, total, len(plan)


if __name__ == "__main__":
    print(*build(sys.argv[1]))
