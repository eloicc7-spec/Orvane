"""Project 02 learning system — independent of ViceCrypta (own files under projects/p02/analytics/, nothing shared).
Learns which SHOTS (semantic prompt/category, clip, camera move, length, light, motion), MUSIC (style, bpm, section
energy), THEMES and EMOTIONS hold attention, by aligning each video's retention curve with its EDL.
Commands:
  ingest <edl.json>                       register a rendered video (shots, music, theme) → analytics/videos.json
  metrics <video_id> <metrics.json>       attach platform metrics: {"platform":..,"views":..,"retention":[[t_sec, pct],...],
                                          "avg_view_pct":.., "likes":.., "shares":.., "saves":..} (manual export or API later)
  report                                  per-feature hold scores, experiments, learnings by evidence class
  weights                                 write analytics/weights.json (boosts the editor may read); needs >=3 videos with data
Evidence classes (same discipline as ViceCrypta): pending hypothesis < preliminary (>=3 videos) < consolidated (>=8 videos,
consistent sign) ; discarded when the sign flips. One main variable per experiment."""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

A = Path(__file__).resolve().parents[1] / "analytics"
A.mkdir(exist_ok=True)
DB = A / "videos.json"
CATS = {"car": ["car", "tail lights", "tachometer", "engine"], "moto": ["motorcycl", "motorcyclist"], "yacht": ["yacht", "boat", "sail", "speedboat"],
        "sea": ["sea", "coast", "beach", "island", "cliff", "water"], "people": ["woman", "friends", "couple", "people", "hands", "dj"],
        "luxury_detail": ["champagne", "glass", "restaurant", "table", "watch"], "snow": ["ski", "snow", "mountain", "chairlift", "chalet"],
        "sunset": ["sunset", "golden"], "party": ["party", "dancing", "fireworks", "dj"], "home": ["villa", "pool", "fireplace", "chalet"]}


def load():
    return json.loads(DB.read_text()) if DB.exists() else {}


def save(d):
    DB.write_text(json.dumps(d, indent=1, ensure_ascii=False))


def cats(prompt):
    p = (prompt or "").lower()
    return [c for c, kws in CATS.items() if any(k in p for k in kws)] or ["other"]


def ingest(edl_path):
    e = json.loads(Path(edl_path).read_text())
    d = load()
    t = 0.0
    shots = []
    for s in e["shots"]:
        shots.append({**s, "t0": round(t, 3), "t1": round(t + s["dur"], 3), "cats": cats(s.get("prompt"))})
        t += s["dur"]
    mm = e.get("music_meta", {})
    d[e["id"]] = {"title": e.get("title"), "duration": e["duration"], "look": e.get("look"), "music": {"style": mm.get("style"), "bpm": mm.get("bpm"),
                  "accents": mm.get("accents"), "plan": mm.get("plan")}, "shots": shots, "metrics": d.get(e["id"], {}).get("metrics", []),
                  "ingested": time.strftime("%Y-%m-%d")}
    save(d)
    print("ingested", e["id"], len(shots), "shots")


def metrics(vid, path):
    d = load()
    m = json.loads(Path(path).read_text())
    m["added"] = time.strftime("%Y-%m-%d")
    d[vid]["metrics"].append(m)
    save(d)
    print("metrics attached", vid, m.get("platform"))


def shot_hold(v):
    """retention change during each shot (percentage points per second, higher = holds better); None without a curve"""
    curves = [m["retention"] for m in v["metrics"] if m.get("retention")]
    if not curves:
        return None
    out = []
    for s in v["shots"]:
        vals = []
        for c in curves:
            c = np.array(c, float)
            r0, r1 = np.interp([s["t0"], s["t1"]], c[:, 0], c[:, 1])
            vals.append((r1 - r0) / max(0.2, s["t1"] - s["t0"]))
        out.append(float(np.mean(vals)))
    return out


def report():
    d = load()
    feat = defaultdict(list)
    n_data = 0
    for vid, v in d.items():
        h = shot_hold(v)
        if h is None:
            continue
        n_data += 1
        base = float(np.mean(h))
        for s, x in zip(v["shots"], h):
            rel = x - base
            for c in s["cats"]:
                feat[f"cat:{c}"].append(rel)
            feat[f"move:{s['move']}"].append(rel)
            feat[f"len:{'short' if s['dur'] < 0.8 else 'mid' if s['dur'] < 1.6 else 'long'}"].append(rel)
            feat[f"section:{s['section']}"].append(rel)
            if s["shot"] == 0:
                feat[f"hook_cat:{s['cats'][0]}"].append(x)
        feat[f"music:{v['music']['style']}"].append(base)
    lines = [f"# P02 learning report — {time.strftime('%Y-%m-%d')}", f"Videos registered: {len(d)} · with retention data: {n_data}", ""]
    if n_data == 0:
        lines.append("No platform data yet (nothing published). All learnings remain *pending hypotheses*.")
    else:
        lines += ["| feature | n shots | mean relative hold | class |", "|---|---|---|---|"]
        for k, xs in sorted(feat.items(), key=lambda kv: -np.mean(kv[1])):
            cls = "consolidated" if n_data >= 8 and len(xs) >= 20 else "preliminary" if n_data >= 3 else "pending"
            lines.append(f"| {k} | {len(xs)} | {np.mean(xs):+.3f} | {cls} |")
    lines += ["", "## Registered videos"] + [f"- {k}: {v['title']} · {v['duration']:.1f} s · {len(v['shots'])} shots · music {v['music']['style']} {v['music']['bpm']} BPM"
                                             for k, v in d.items()]
    out = A / "learning_report.md"
    out.write_text("\n".join(lines) + "\n")
    print(out)
    return feat, n_data


def weights():
    feat, n = report()
    if n < 3:
        print("not enough data (<3 videos with retention) — weights unchanged")
        return
    w = {k: round(float(np.clip(np.mean(x) * 2, -0.5, 0.5)), 3) for k, x in feat.items() if len(x) >= 5}
    (A / "weights.json").write_text(json.dumps(w, indent=1))
    print("weights written", len(w))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"ingest": lambda: ingest(sys.argv[2]), "metrics": lambda: metrics(sys.argv[2], sys.argv[3]), "report": report, "weights": weights}[cmd]()
