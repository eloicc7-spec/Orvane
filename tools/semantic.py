"""Semantic shot search with CLIP ViT-B/32 (OpenAI weights, MIT; ONNX port, runs on CPU, 0 USD).
embed_clip(name): 2 fps keyframes → image embeddings (cached .npy). score(name, text) → per-keyframe similarity."""
import json
import subprocess
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

M = Path("/home/user/Vicecrypta-/projects/p02/models/clip")
FOOT = Path("/home/user/Vicecrypta-/projects/p02/footage")
CACHE = Path("/home/user/Vicecrypta-/projects/p02/v3/clipemb")
CACHE.mkdir(parents=True, exist_ok=True)
_v = _t = _tok = None
MEAN = np.array([0.48145466, 0.4578275, 0.40821073], np.float32)
STD = np.array([0.26862954, 0.26130258, 0.27577711], np.float32)


def _load():
    global _v, _t, _tok
    if _v is None:
        so = ort.SessionOptions()
        so.intra_op_num_threads = 4
        _v = ort.InferenceSession(str(M / "vision_model_quantized.onnx"), so)
        _t = ort.InferenceSession(str(M / "text_model_quantized.onnx"), so)
        _tok = Tokenizer.from_file(str(M / "tokenizer.json"))
        _tok.enable_padding(length=77, pad_id=49407)
        _tok.enable_truncation(77)


def embed_clip(name, fps=2):
    f = CACHE / f"{name}.npy"
    if f.exists():
        return np.load(f)
    _load()
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(FOOT / f"{name}.mp4"), "-vf",
                          f"fps={fps},scale=224:224:force_original_aspect_ratio=increase,crop=224:224",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.uint8).reshape(-1, 224, 224, 3).astype(np.float32) / 255
    x = ((x - MEAN) / STD).transpose(0, 3, 1, 2)
    outs = []
    inp = _v.get_inputs()[0].name
    for i in range(0, len(x), 16):
        o = _v.run(None, {inp: x[i:i + 16]})
        outs.append(o[0] if o[0].ndim == 2 else o[1])
    e = np.concatenate(outs)
    e = e / np.linalg.norm(e, axis=1, keepdims=True)
    np.save(f, e)
    return e


_tcache = {}


def text_emb(t):
    if t in _tcache:
        return _tcache[t]
    _load()
    enc = _tok.encode(t)
    ids = np.array([enc.ids], np.int64)
    feeds = {}
    for i in _t.get_inputs():
        feeds[i.name] = ids if "input" in i.name else np.array([enc.attention_mask], np.int64)
    o = _t.run(None, feeds)
    e = o[0] if o[0].ndim == 2 else o[1]
    e = e[0] / np.linalg.norm(e[0])
    _tcache[t] = e
    return e


def score(name, text, neg=None):
    e = embed_clip(name)
    s = e @ text_emb(text)
    if neg:
        s = s - 0.5 * (e @ text_emb(neg))
    return s  # one value per 0.5 s


if __name__ == "__main__":
    import sys
    s = score(sys.argv[1], sys.argv[2])
    print(sys.argv[1], round(float(s.max()), 3), round(float(s.mean()), 3), int(s.argmax()) / 2, "s")
