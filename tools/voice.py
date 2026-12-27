"""Project 02 narration with Kokoro-82M ONNX (Apache-2.0, local, free). Writes voice/<ID>.wav + voice/<ID>.json (line timings)."""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

P02 = Path(__file__).resolve().parents[1]
M = P02.parents[1] / ".models"


def make(fid, gap=0.45, lead=0.8, speed=0.92):
    f = json.loads((P02 / "scripts" / "films.json").read_text())[fid]
    if not f.get("voice"):
        return None
    k = Kokoro(str(M / "kokoro-v1.0.onnx"), str(M / "voices-v1.0.bin"))
    sr, parts, t, marks = 24000, [np.zeros(int(lead * 24000), np.float32)], lead, []
    for line in f["lines"]:
        a, sr = k.create(line, voice=f["voice"], speed=speed, lang="en-us" if f["voice"][0] == "a" else "en-gb")
        a = np.asarray(a, np.float32)
        nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, nz[0] - 200): nz[-1] + 800] if len(nz) else a
        marks.append({"text": line, "start": round(t, 3), "end": round(t + len(a) / sr, 3)})
        parts += [a, np.zeros(int(gap * sr), np.float32)]
        t += len(a) / sr + gap
    out = P02 / "voice"
    out.mkdir(exist_ok=True)
    sf.write(out / f"{fid}.wav", np.concatenate(parts), sr)
    (out / f"{fid}.json").write_text(json.dumps({"duration": round(t, 3), "lines": marks}, indent=1))
    return round(t, 2)


if __name__ == "__main__":
    for fid in sys.argv[1:]:
        print(fid, make(fid))
