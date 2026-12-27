"""Project 02 film engine (FFmpeg graph + numpy audio). One EDL per film (projects/p02/scripts/edl.json):
shots of licensed real footage or code-made illustrations, vertical crop + slow push (zoompan on a 2× canvas),
"Golden/Blue Hour" grade (teal shadows, warm highlights, halation on lights, fine grain, vignette), signature open
(letterbox bars retract) and ending (warm horizon line), Caladea captions, honesty labels, music ducked under the voice.
Usage: python film.py <ID> [out.mp4]"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

P02 = Path(__file__).resolve().parents[1]
FONT_SERIF = "/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf"
FONT_LIGHT = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
W, H, FPS, XF = 1080, 1920, 30, 0.6
SR = 48000


def find_fonts():
    global FONT_SERIF, FONT_LIGHT
    out = subprocess.run(["fc-list", "--format", "%{file}\n"], capture_output=True, text=True).stdout.split()
    FONT_SERIF = next((f for f in out if "Caladea-Regular" in f), FONT_SERIF)
    FONT_LIGHT = next((f for f in out if "Inter-Light" in f or "InterDisplay-Light" in f), FONT_LIGHT)


def esc(p):
    return str(p).replace(":", r"\:").replace("'", r"\'")


def alpha(t0, t1, fade=0.45):
    return (f"if(lt(t,{t0:.2f}),0,if(lt(t,{t0 + fade:.2f}),(t-{t0:.2f})/{fade},if(lt(t,{t1 - fade:.2f}),1,"
            f"if(lt(t,{t1:.2f}),({t1:.2f}-t)/{fade},0))))")


def chunks(text, maxc=34):
    out, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > maxc:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + ([cur] if cur else [])


# ---------------------------------------------------------------- audio
def ambience(kind, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(len(kind))
    w = rng.normal(0, 1, n).astype(np.float32)
    lp = lambda x, k: np.convolve(x, np.ones(k) / k, "same")  # noqa: E731
    if kind == "sea":
        a = lp(w, 60) * (0.55 + 0.45 * np.sin(2 * np.pi * t / 6.5) ** 2)
    elif kind == "rain":
        a = (w - lp(w, 8)) * 0.35 + lp(w, 30) * 0.4
    elif kind == "fire":
        a = lp(w, 200) * 0.6
        for s in rng.integers(0, n - 200, int(dur * 9)):
            a[s:s + 120] += rng.normal(0, 0.6, 120) * np.exp(-np.arange(120) / 25)
    elif kind == "city":
        a = lp(w, 300) * 1.2 + 0.05 * np.sin(2 * np.pi * 55 * t)
    elif kind == "tick":
        a = lp(w, 400) * 0.15
        for k in np.arange(0, dur, 0.5):
            i = int(k * SR)
            a[i:i + 300] += np.sin(2 * np.pi * (2400 if int(k * 2) % 2 else 1900) * np.arange(min(300, n - i)) / SR) * np.exp(-np.arange(min(300, n - i)) / 40) * 0.8
    else:  # air/wind
        a = lp(w, 120) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 9))
    a = a / (np.abs(a).max() + 1e-6)
    return a.astype(np.float32)


def load(path, dur):
    x, sr = sf.read(str(path), always_2d=True)
    x = x.mean(1)
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    out = np.zeros(int(dur * SR), np.float32)
    out[:min(len(x), len(out))] = x[:len(out)]
    return out


def mix(edl, dur, out_wav):
    n = int(dur * SR)
    music = load(P02 / "music" / f"{edl['music']}.wav", dur)
    voice = np.zeros(n, np.float32)
    if edl.get("voice"):
        v = load(P02 / "voice" / f"{edl['id']}.wav", dur)
        off = int(edl.get("vo_offset", 0.6) * SR)
        voice[off:] = v[:n - off]
    env = np.convolve(np.abs(voice), np.ones(SR // 10) / (SR // 10), "same")
    duck = 1 - 0.55 * np.clip(env / (env.max() + 1e-6) * 4, 0, 1)
    amb = sum(ambience(k, dur) * g for k, g in edl.get("ambience", {}).items()) if edl.get("ambience") else 0
    sfx = np.zeros(n, np.float32)
    for t, name, g in edl.get("sfx", []):
        s = load(P02 / "sfx" / name, min(6, dur))
        i = int(t * SR)
        m = min(len(s), n - i)
        if m > 0:
            sfx[i:i + m] += s[:m] * g
    # sonic logo: low piano-like note + air at 0 s
    tt = np.arange(int(2.5 * SR)) / SR
    logo = (np.sin(2 * np.pi * 65.4 * tt) + 0.4 * np.sin(2 * np.pi * 130.8 * tt)) * np.exp(-tt * 1.6) * 0.35
    sfx[:len(logo)] += logo
    fade = np.minimum(1, np.minimum(np.arange(n) / (0.4 * SR), (n - np.arange(n)) / (1.5 * SR)))
    y = (music * 0.6 * duck + voice * 1.0 + amb + sfx) * fade
    tmp = out_wav.with_suffix(".pre.wav")
    sf.write(tmp, np.stack([y, y], 1), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), str(out_wav)], check=True)
    tmp.unlink()


# ---------------------------------------------------------------- video
def build(fid, out=None):
    t_start = time.time()
    find_fonts()
    edl = json.loads((P02 / "scripts" / "edl.json").read_text())[fid]
    edl["id"] = fid
    film = json.loads((P02 / "scripts" / "films.json").read_text())[fid]
    shots = edl["shots"]
    dur = sum(s["d"] for s in shots) - XF * (len(shots) - 1)
    ins, fc = [], []
    for i, s in enumerate(shots):
        src = P02 / s["src"] if "/" in s["src"] else P02 / "footage" / f"{s['src']}.mp4"
        ins += ["-ss", str(s.get("ss", 0)), "-t", f"{s['d'] + 0.1:.2f}", "-i", str(src)]
        fx = s.get("x", 0.5)
        push = s.get("push", 0.04)
        frames = int(s["d"] * FPS) + 3
        crop = f"crop=w='min(iw,ih*9/16)':h='min(ih,iw*16/9)':x='(iw-min(iw,ih*9/16))*{fx}':y='(ih-min(ih,iw*16/9))*{s.get('y', 0.5)}'"
        speed = f",setpts=PTS/{s['speed']}" if s.get("speed") else ""
        fc.append(f"[{i}:v]fps={FPS}{speed},{crop},scale=2160:3840:flags=lanczos,setsar=1,"
                  f"zoompan=z='1+{push}*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
                  f"trim=duration={s['d']:.2f},setpts=PTS-STARTPTS,format=yuv420p[s{i}]")
    prev, off = "s0", shots[0]["d"] - XF
    for i in range(1, len(shots)):
        tr = shots[i].get("tr", "fade")
        fc.append(f"[{prev}][s{i}]xfade=transition={tr}:duration={XF}:offset={off:.2f}[x{i}]")
        prev, off = f"x{i}", off + shots[i]["d"] - XF
    g = edl.get("grade", {})
    fc.append(f"[{prev}]eq=contrast={g.get('contrast', 1.06)}:saturation={g.get('sat', 1.05)}:gamma={g.get('gamma', 0.98)},"
              f"colorbalance=rs={g.get('rs', -0.04)}:gs=0:bs={g.get('bs', 0.07)}:rh={g.get('rh', 0.07)}:gh=0.01:bh={g.get('bh', -0.06)},"
              f"split[base][hl];[hl]lutyuv=y='if(gt(val,205),val,0)':u=128:v=128,gblur=sigma=24[glow];"
              f"[base][glow]blend=all_mode=screen:all_opacity=0.32,vignette=PI/5,noise=alls=6:allf=t+u[g]")
    # overlays
    txt = P02 / "logs" / f"txt_{fid}"
    txt.mkdir(parents=True, exist_ok=True)
    ov, k = [], 0

    def dt(text, x, y, size, t0, t1, font=FONT_SERIF, color="0xF4F1EA", spacing=0, shadow=True):
        nonlocal k
        f = txt / f"{k}.txt"
        f.write_text(text)
        k += 1
        sh = ":shadowcolor=black@0.6:shadowx=0:shadowy=3" if shadow else ""
        ov.append(f"drawtext=fontfile='{esc(font)}':textfile='{esc(f)}':fontsize={size}:fontcolor={color}:x={x}:y={y}"
                  f":alpha='{alpha(t0, t1)}':text_align=C{sh}" + (f":line_spacing={spacing}" if spacing else ""))
    dt(edl.get("chapter", film["series"]).upper(), 70, 190, 30, 0.9, 4.5, FONT_LIGHT, "0xF4F1EA@0.9", shadow=False)
    if film.get("label"):
        dt(film["label"], "w-tw-60", 196, 26, 0.6, dur - 0.2, FONT_LIGHT, "0xFFFFFF@0.85", shadow=False)
    if film.get("source"):
        dt(f"Source: {film['source']}", "(w-tw)/2", 1750, 28, 1.0, dur - 0.4, FONT_LIGHT, "0xF4F1EA@0.8", shadow=False)
    dt("\n".join(chunks(film["title"], 24)), "(w-tw)/2", 300, 62, 0.8, 3.8, FONT_SERIF, spacing=14)
    if film.get("voice"):
        vj = json.loads((P02 / "voice" / f"{fid}.json").read_text())
        off = edl.get("vo_offset", 0.6)
        for ln in vj["lines"]:
            cs = chunks(ln["text"])
            total = sum(len(c) for c in cs)
            t = ln["start"] + off
            for c in cs:
                d = (ln["end"] - ln["start"]) * len(c) / total
                dt(c, "(w-tw)/2", 1420, 60, t - 0.05, t + d + 0.25)
                t += d
    for c in edl.get("cards", []):
        dt("\n".join(chunks(c["text"], 24)), "(w-tw)/2", c.get("y", 1380), c.get("size", 68), c["t0"], c["t1"], spacing=16)
    T = dur - 2.6
    bar = 230
    grad = P02 / "logs" / "grad.png"
    if not grad.exists():  # legibility: soft dark gradient at the bottom (captions) and top (titles), part of the look
        from PIL import Image
        a = np.zeros((H, W), np.uint8)
        yy = np.arange(H)
        a[:, :] = np.clip(np.where(yy > 1100, (yy - 1100) / 820 * 175, np.where(yy < 520, (520 - yy) / 520 * 120, 0)), 0, 175)[:, None]
        Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a]), "RGBA").save(grad)
    ins += ["-loop", "1", "-t", f"{dur:.2f}", "-i", str(grad)]
    fc.append(f"[g][{len(shots)}:v]overlay=0:0,format=yuv420p[gg]")
    fc.append("[gg]" + ",".join(ov) + "[t0]")
    # signature open: letterbox bars slide away (overlay supports t; drawbox's 't' is thickness, not time)
    fc.append(f"color=c=black:s={W}x{bar}:d={dur:.2f}[bt];color=c=black:s={W}x{bar}:d={dur:.2f}[bb]")
    fc.append(f"[t0][bt]overlay=x=0:y='-{bar}*min(1,t/0.9)':eval=frame[t1];[t1][bb]overlay=x=0:y='H-{bar}+{bar}*min(1,t/0.9)':eval=frame[t2]")
    # signature ending: warm horizon line fades in under the last words
    fc.append(f"color=c=0xFFB078:s=648x3:d={dur:.2f},format=rgba,fade=t=in:st={T:.2f}:d=1.2:alpha=1[hz]")
    fc.append(f"[t2][hz]overlay=x=(W-w)/2:y=1640:eval=frame[v]")
    out = Path(out) if out else P02 / "renders" / f"{fid}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    vtmp = out.with_suffix(".v.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{dur:.2f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(vtmp)], check=True)
    awav = out.with_suffix(".a.wav")
    mix(edl, dur, awav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vtmp), "-i", str(awav), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", "-shortest", str(out)], check=True)
    vtmp.unlink()
    awav.unlink()
    rec = {"film": fid, "file": str(out), "seconds": round(dur, 2), "render_s": round(time.time() - t_start, 1), "cost_usd": 0.0}
    with open(P02 / "logs" / "renders.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


if __name__ == "__main__":
    print(json.dumps(build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None), indent=1))
