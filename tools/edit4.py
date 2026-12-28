"""Project 02 v4 editor — hand-built edit decision lists (EDL), cut on the music grid.
Each shot: clip, in-point, length in beats, speed, camera move, crop centre, optional flash/punch on the cut.
Grade per film (look), per-shot exposure match, grain, vignette; minimal texts (4 typographic styles from the
reference analysis); motion-graphic segments (pre-rendered by gfx4.py) can be used as shots ("gfx:<file>").
python edit4.py <spec.json> [--draft]   → /home/user/p02data/v4/renders/<id>.mp4 (+ edl json in the repo)"""
import json
import subprocess
import sys
from pathlib import Path

DATA = Path("/home/user/p02data")
FOOT = DATA / "footage"
FONTS = DATA / "fonts"
OUT = DATA / "v4" / "renders"
REPO = Path(__file__).resolve().parents[1]
W, H, FPS = 1080, 1920, 30

LOOKS = {
    # deep blacks, practical lights, low saturation with one accent kept alive
    "noir": "eq=contrast=1.12:saturation=0.78:gamma=0.92,curves=all='0/0 0.18/0.10 0.5/0.47 0.82/0.86 1/0.97',"
            "colorbalance=bs=0.05:gs=0.01:rs=-0.02:rh=0.04:bh=-0.02,vibrance=intensity=0.25",
    # bright alpine: clean whites, blue sky, warm skin
    "alpine": "eq=contrast=1.05:saturation=1.08:gamma=1.02,curves=all='0/0.02 0.3/0.29 0.65/0.70 1/0.99',"
              "colorbalance=rm=0.03:gm=0.0:bm=-0.02:bs=0.03,vibrance=intensity=0.15",
    # sunset teal-orange
    "dream": "eq=contrast=1.08:saturation=1.1,curves=all='0/0.02 0.25/0.22 0.6/0.63 1/0.98',"
             "colorbalance=rs=-0.04:bs=0.06:rh=0.07:gh=0.02:bh=-0.05,vibrance=intensity=0.2",
    # monochrome with gold kept (Winning Mentality)
    "mono": "eq=contrast=1.15:saturation=0.25:gamma=0.95,curves=all='0/0 0.2/0.12 0.6/0.6 1/0.98'",
}
TEXT_STYLES = {
    # Arvelor-like: small spaced caps, centre
    "caps": dict(font="Montserrat-Regular.ttf", size=44, spaced=True, color="F4EFE6", y=880),
    # UGC lowercase with ellipsis, serif
    "lower": dict(font="Cormorant-Medium.ttf", size=70, spaced=False, color="FFFFFF", y=860, border=2),
    # one huge word
    "big": dict(font="Anton-Regular.ttf", size=200, spaced=False, color="FFFFFF", y=820),
    # small label (chapter / UI)
    "label": dict(font="Montserrat-SemiBold.ttf", size=30, spaced=True, color="D9C29A", y=1180),
}


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"ffmpeg failed: {' '.join(map(str, cmd))[:300]}\n{r.stderr[-1500:]}")
    return r.stdout


def probe(f):
    j = json.loads(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                       "-of", "json", str(f)]))
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def luma(f, t):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(f), "-frames:v", "1", "-vf",
                          "scale=64:-1,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return sum(out) / max(1, len(out)) / 255


def esc(t):
    return t.replace("\\", "\\\\").replace("'", "\u2019").replace(":", "\\:").replace(",", "\\,").replace("%", "\\%")


def drawtext(x, beat):
    st = dict(TEXT_STYLES[x.get("style", "caps")])
    st.update({k: x[k] for k in ("size", "y", "color", "font") if k in x})
    txt = x["t"]
    if st["spaced"]:
        txt = "  ".join(" ".join(w) for w in txt.split(" "))
    t0, t1 = x["t0"], x["t1"]
    fi, fo = x.get("fade_in", 0.22), x.get("fade_out", 0.18)
    a = f"if(lt(t,{t0}),0,if(lt(t,{t0 + fi}),(t-{t0})/{fi},if(lt(t,{t1 - fo}),1,if(lt(t,{t1}),({t1}-t)/{fo},0))))"
    rise = x.get("rise", 10)
    y = f"{st['y']}+{rise}*(1-min(1,max(0,(t-{t0})/{fi})))"
    return (f"drawtext=fontfile={FONTS / st['font']}:text='{esc(txt)}':fontsize={st['size']}:fontcolor=0x{st['color']}:"
            f"x=(w-text_w)/2:y='{y}':alpha='{a}':shadowcolor=black@0.55:shadowx=0:shadowy=2"
            + (f":borderw={st['border']}:bordercolor=black@0.35" if st.get("border") else ""))


def shot(i, s, dur, look, wd, draft):
    """one shot → 1080x1920 intermediate, exactly `dur` seconds"""
    out = wd / f"s{i:02d}.mp4"
    src = s["clip"]
    if src.startswith("gfx:"):
        f = DATA / "v4" / "gfx" / src[4:]
        vf = f"scale={W}:{H},setsar=1,fps={FPS},trim=duration={dur:.4f},setpts=PTS-STARTPTS"
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{s.get('in', 0):.3f}", "-i", str(f), "-vf", vf, "-an", "-c:v", "libx264",
            "-crf", "12", "-preset", "veryfast" if draft else "slow", "-pix_fmt", "yuv420p", "-t", f"{dur:.4f}", str(out)])
        return out
    f = FOOT / f"{src}.mp4"
    if not f.exists() and s.get("fallback"):
        print("  fallback", src, "->", s["fallback"])
        f = FOOT / f"{s['fallback']}.mp4"
        s["clip"] = s["fallback"]
    w, h, D = probe(f)
    sp = s.get("speed", 1.0)
    src_len = dur * sp
    t_in = min(s.get("in", 0.0), max(0, D - src_len - 0.05))
    # cover scale with headroom for the move
    z0, z1 = {"push": (1.0, 1.12), "pull": (1.12, 1.0), "punch": (1.10, 1.0), "none": (1.02, 1.02),
              "panL": (1.10, 1.10), "panR": (1.10, 1.10), "rise": (1.10, 1.10)}[s.get("move", "push")]
    z0 *= s.get("zoom", 1.0)
    z1 *= s.get("zoom", 1.0)
    cover = max(W / w, H / h)
    T = dur
    zexpr = f"({z0}+({z1}-{z0})*min(1,t/{T:.4f}))"
    if s.get("move") == "punch":  # fast settle in the first 0.25 s
        zexpr = f"({z1}+({z0}-{z1})*exp(-t/0.08))"
    sw = f"ceil({w}*{cover:.6f}*{zexpr}/2)*2"
    shh = f"ceil({h}*{cover:.6f}*{zexpr}/2)*2"
    cx = s.get("x", 0.5)
    cy = s.get("y", 0.5)
    if s.get("move") == "panL":
        cxe = f"({cx}+0.06-0.12*min(1,t/{T:.4f}))"
    elif s.get("move") == "panR":
        cxe = f"({cx}-0.06+0.12*min(1,t/{T:.4f}))"
    else:
        cxe = f"{cx}"
    cye = f"({cy}+0.05-0.10*min(1,t/{T:.4f}))" if s.get("move") == "rise" else f"{cy}"
    # exposure match toward the film's target mid-grey
    target = {"noir": 0.26, "alpine": 0.55, "dream": 0.42, "mono": 0.30}[look]
    m = luma(f, t_in + src_len / 2)
    g = max(0.75, min(1.35, (target / max(m, 0.03)) ** 0.35)) * s.get("gain", 1.0)
    flt = [f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}",
           f"scale=w='{sw}':h='{shh}':eval=frame:flags=lanczos",
           f"crop={W}:{H}:x='max(0,min(iw-{W},iw*{cxe}-{W}/2))':y='max(0,min(ih-{H},ih*{cye}-{H}/2))'", "setsar=1",
           f"eq=brightness={(g - 1) * 0.12:.4f}:gamma={g:.4f}", LOOKS[look]]
    if s.get("hflip"):
        flt.insert(2, "hflip")
    if s.get("flash"):  # white flash on the first 3 frames (drop cut)
        flt.append(f"eq=brightness='0.55*max(0,1-t/0.10)':eval=frame")
    flt += [f"trim=duration={dur:.4f}", "setpts=PTS-STARTPTS", "format=yuv420p"]
    sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{t_in:.3f}", "-t", f"{src_len + 0.2:.3f}", "-i", str(f), "-vf", ",".join(flt),
        "-an", "-c:v", "libx264", "-crf", "12", "-preset", "veryfast" if draft else "slow", "-r", str(FPS), str(out)])
    return out


def build(spec_path, draft=False):
    spec = json.loads(Path(spec_path).read_text())
    fid = spec["id"]
    wd = DATA / "v4" / "work" / fid
    wd.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    mj = json.loads(Path(spec["music"]).with_suffix(".json").read_text())
    beat = mj["beat"]
    t, files, edl = 0.0, [], []
    for i, s in enumerate(spec["shots"]):
        dur = s["beats"] * beat if "beats" in s else s["dur"]
        # frame-exact boundaries on the beat grid
        start_f, end_f = round(t * FPS), round((t + dur) * FPS)
        d = (end_f - start_f) / FPS
        files.append(shot(i, s, d, spec["look"], wd, draft))
        edl.append({**s, "t0": round(start_f / FPS, 3), "dur": round(d, 3)})
        t += dur
    total = round(t * FPS) / FPS
    lst = wd / "list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in files))
    cat = wd / "cat.mp4"
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(cat)])
    texts = [drawtext(x, beat) for x in spec.get("texts", [])]
    post = ["setsar=1", f"vignette=angle=PI/{spec.get('vignette', 5)}", f"noise=alls={spec.get('grain', 5)}:allf=t"] + texts
    if spec.get("fade_out", True):
        post.append(f"fade=t=out:st={total - 0.35:.3f}:d=0.35")
    out = OUT / f"{fid}.mp4"
    lufs = spec.get("lufs", -14)
    af = f"atrim=0:{total:.3f},afade=t=out:st={total - 0.6:.3f}:d=0.6,loudnorm=I={lufs}:TP=-1.0:LRA=9"
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(cat), "-ss", f"{spec.get('music_in', 0)}", "-i", spec["music"],
        "-filter_complex", f"[0:v]{','.join(post)}[v];[1:a]{af}[a]", "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-crf", "17" if not draft else "22", "-preset", "slow" if not draft else "veryfast",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
        "-t", f"{total:.3f}", str(out)])
    sar = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,sample_aspect_ratio", "-of", "csv=p=0", str(out)]).strip()
    if sar != f"{W},{H},1:1":
        raise SystemExit(f"QA: output is {sar}, expected {W},{H},1:1 (square pixels)")
    (REPO / "scripts" / "v4").mkdir(parents=True, exist_ok=True)
    (REPO / "scripts" / "v4" / f"{fid}.edl.json").write_text(json.dumps(
        {"id": fid, "title": spec.get("title"), "duration": total, "bpm": mj["bpm"], "music": Path(spec["music"]).name,
         "shots": edl, "texts": spec.get("texts", [])}, indent=1))
    print(out, round(total, 2), "s", len(files), "shots")
    return out


if __name__ == "__main__":
    build(sys.argv[1], "--draft" in sys.argv)
