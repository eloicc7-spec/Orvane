"""V12 pilots A, B, C, E as hand EDLs (beats). python mk12.py → V12_*.json + check. Ids 9011xxx / 9012xxx = the owner's ChatGPT images (tools/still_move.py, tools/same_man.py)."""
import json, sys
from pathlib import Path
D = Path(__file__).parent; sys.path.insert(0, str(D.parents[1] / "tools")); import sb_rights
def S(c, i, b, x=.5, **k): return {"clip": str(c), "in": i, "beats": b, "x": x, **k}
def out(d): (D / f"{d['id']}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False)); return d["shots"]
P = lambda c, i, b, x=.5, **k: S(f"={c}", i, b, x, **k)
A = out({"id": "V12_A_ultima_luz", "bpm": 120, "look": "dusk", "texts": [], "shots": [                      # one car, one road, one evening
    S(352908835, 2.7, 5, [[0, .62], [.5, .62], [1, .5]]), S(352951933, 3, 1), S(352908912, 18, 2, .62, zoom=1.2), S(352908815, 2.2, 1.5, .72), S(352972014, 3.2, 2, .59, zoom=1.3), S(352908841, 11.4, 1.5, .55, zoom=1.25), S(354272107, 6, 1, .7, speed=2),
    S(352951793, 2.1, 1.5, .45), S(352951844, .3, .75, .35), S(352951904, 7.6, .75, .5, gain=1.25), S(352951873, 2.4, 1, .8), S(352972052, 3.6, 4, .42)]})                                # night speeds up, the sun comes back on the car: loops into frame 1
LX = [(355374760, 4.2, .5, {}), (358065726, 1.6, .5, {}), (355210693, 9, .5, {}), (356563750, 3, .5, {}), (355185711, 2.4, .5, {}), (359537286, 14, .5, {}), (359056990, 3.5, .5, {"zoom": 1.5}), (354999582, 13, .5, {"zoom": 1.2})]
m = dict(look="mono")
B = out({"id": "V12_B_suerte", "bpm": 150, "look": "dusk", "shots": [S(354315956, 3, 2.5, zoom=[[0, 1.05], [1, 1.2]])] + [P(c, i, .5, x, **k) for c, i, x, k in LX] + [
    S(353760067, 8.4, 1.5, **m), S(356893822, 2.2, 1, gain=1.2, **m), S(354905165, .5, 1.25, **m), S(353342019, 8.8, 1, **m), S(354243756, 2.8, 1.25, **m), S(353846609, 8.2, 1, **m), S(359535210, 9, 3.5, .48, zoom=[[0, 1.0], [1, 1.35]], gain=1.3)],
    "texts": [{"t": "¿SUERTE?", "b0": .4, "b1": 6.45, "style": "big", "size": 230, "y": 1290, "fi": .02, "fo": .01}, {"t": "NO.", "b0": 6.5, "b1": 7.95, "style": "big", "size": 300, "y": 1230, "fi": .02, "fo": .01}, {"t": "HORAS.", "b0": 8, "b1": 16.9, "style": "big", "size": 250, "y": 1270, "fi": .02, "fo": .1}]})
C = out({"id": "V12_C_salta", "bpm": 84, "look": "riviera", "texts": [], "shots": [                         # one leap: air, water, silence, sail, night
    S(355419720, .25, 4, [[0, .2], [.3, .45], [1, .6]]), S(355079839, .7, 3, [[0, .47], [.45, .52], [1, .55]]), S(354971514, .9, 3, [[0, .5], [1, .42]]), S(355419950, .9, 1.5, .55), S(354972084, 5.4, 1, .55), S(355096579, 13.2, 2, .55),
    S(355458607, 9.5, 2.5, .47, zoom=1.1), S(358219604, 14, 1.5, .56, zoom=1.2), S(355352543, 2.9, 4, .5)]})
Q = lambda n, i, b, **k: S(9012100 + n, i, b, zoom=1.0, **k)
E = out({"id": "V12_E_el_no", "bpm": 100, "look": "gold", "shots": [                                       # one man; in every scene a light goes off or on
    Q(1, .1, 4), Q(2, 0, 1.5), Q(5, .35, 3), Q(7, 0, 2.5), Q(8, 0, 1.5), Q(9, 0, 1), Q(10, 0, 3.5), Q(11, 0, 1), Q(12, 0, .5), Q(13, 0, .5), Q(14, 0, .5), Q(15, 0, .5), Q(16, 0, 1), Q(4, 0, .5), Q(3, 0, .5), Q(18, 0, .5),
    Q(17, .3, 2.5), Q(19, 0, 1.5), Q(20, 0, 5), S(9011007, .6, 3)],
    "texts": [{"t": "TODOS\nSE FUERON.", "b0": 2.05, "b1": 4.0, "style": "big", "size": 150, "lead": 1.16, "y": 330, "fi": .05, "fo": .02}, {"t": "ÉL NO.", "b0": 29.0, "b1": 31.45, "style": "big", "size": 150, "y": 985, "fi": .02, "fo": .02}]})
u = [s["clip"].lstrip("=") for q in (A, B, C, E) for s in q if s["clip"][0] != "#"]; own = {x for x in u if x[:3] == "901" and len(x) == 7}
used = set(json.load(open("/home/user/p02data/v12/used.json"))); r = sb_rights.rights([x for x in u if x not in own])
print("clips", len(u), "propios", len(own), "repetidos", {x for x in u if u.count(x) > 1}, "ya usados", used & set(u) - own, "sin permiso", {k: v for k, v in r.items() if v != "OK"})
