"""V11 pilots A, B, C, E as hand EDLs (beats). python mk11.py → V11_*.json + check. Ids 9011xxx = the owner's ChatGPT images animated by tools/still_move.py."""
import json, sys
from pathlib import Path
D = Path(__file__).parent; sys.path.insert(0, str(D.parents[1] / "tools")); import sb_rights
def S(c, i, b, x=.5, **k): return {"clip": str(c), "in": i, "beats": b, "x": x, **k}
def out(d): (D / f"{d['id']}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False)); return d["shots"]
A = out({"id": "V11_A_una_noche", "bpm": 120, "look": "noir", "texts": [], "shots": [
    S(9011001, 0, 6, gain=1.25), S(353237930, 2.55, 2), S(347275373, 3.4, 2, .62, speed=2), S(355344758, 3, 1), S(359542898, 2, 2), S(358093817, .8, 1), S(359036583, 4.4, 4),
    S(354524435, 4, 1.5, gain=.9), S(353165489, 6.7, 3), S(359049577, 4, 1.5, .3, y=.3, zoom=1.12, gain=1.5),
    S(359541748, 9, .5), S(359145007, 1, .5, .35), S(358965236, 1.2, .5, .42), S(358022787, 1.2, .5, .3, gain=1.4), S(358294061, 2.5, 1, gain=1.2), S(354784323, 19.5, 5, .55, gain=1.7, zoom=[[0, 1.25], [1, 1.32]])]})
P = lambda c, i, b, x=.5, **k: S(f"={c}", i, b, x, **k)
W = [(353731220, 11.2, .35, {}), (354462138, 8.8, .5, {"zoom": 1.25}), (354254864, 10.3, .72, {}), (359251551, 10, .42, {}), (353731130, 10.3, .5, {"sat": .8}), (358897493, 6.5, .5, {}), (355178183, 10.7, .5, {}), (354407288, 4.5, .5, {}), (354967590, 6, .5, {}), (359351676, 7.3, .42, {"gain": 1.5}), (355309814, 5, .5, {}), (359338127, 8.3, .5, {})]
B = out({"id": "V11_B_lo_que_evitas", "bpm": 150, "look": "dusk", "shots": [S(9011004, .15, 7)] + [P(c, i, .5, x, **k) for c, i, x, k in W] + [P(355358795, 7.4, 1, look="mono"), P(358215610, 12.1, 1, .62, look="mono"), P(353917880, 3.9, 1, .72, look="mono", gain=2), S(359314095, .9, 9, zoom=[[0, 1.12], [1, 1.2]], gain=.85)],      # wealth under the first line, effort under the second, then the watch: time
    "texts": [{"t": "LA VIDA\nQUE QUIERES", "b0": 1, "b1": 12.9, "style": "big", "size": 178, "y": 1240, "lead": 1.16, "fi": .02, "fo": .01}, {"t": "CUESTA\nLO QUE EVITAS.", "b0": 13, "b1": 25, "style": "big", "size": 178, "y": 1240, "lead": 1.16, "fi": .02, "fo": .15}]})
C = out({"id": "V11_C_libre", "bpm": 84, "look": "gold", "texts": [], "shots": [
    S(9011007, 0, 5), S(358273465, .6, 2, .62), S(358191436, 9.2, 3, .52), S(359618727, 3, 2.5), S(358240433, 9.5, 2), S(354980448, 1, 2, speed=1.6), S(354957922, 11.4, 2), S(353871130, .3, 3),
    S(355235404, 12.2, 2.5, [[0, .36], [1, .42]], y=.3, zoom=1.35, sat=.8), S(354649068, 5, 1), S(353968939, .9, 4, sat=.55, gain=.92)]})      # one day in order: dawn → sea → road → snow → air → dusk
m = dict(look="mono")
E = out({"id": "V11_E_mismo_hombre", "bpm": 100, "look": "gold", "shots": [
    S(9011081, 0, 5), S(354022262, 4.5, 2, gain=1.5, **m), S(359459968, 8, 2, gain=1.5, **m), S(353428318, 2.8, 1.5, y=.22, zoom=1.4, gain=1.15, **m), S(354114529, 1.2, 1.5, **m), S(359148351, 1.3, 1, **m), S(359085425, .9, 1, **m), S(353545829, 1, 1, **m), S(354114533, 1.7, 1, **m),
    S(355068590, 1.4, .5, **m), S(354661399, 13.5, .5, **m), S(359148577, 4.3, .5, **m), S(355291522, 1.5, .5, .35, **m), S("#e1", 0, 1), S(9011082, 2.6, 7)],
    "texts": [{"t": "MISMO\nHOMBRE.", "b0": .5, "b1": 5, "style": "big", "size": 128, "lead": 1.18, "y": 930, "fi": .15, "fo": .01}, {"t": "OTROS\nHÁBITOS.", "b0": 20.2, "b1": 25.6, "style": "big", "size": 128, "lead": 1.18, "y": 930, "fi": .2, "fo": .25}]})
u = [s["clip"].lstrip("=") for q in (A, B, C, E) for s in q if s["clip"][0] != "#"]; own = {x for x in u if x.startswith("9011")}
used = set(json.load(open("/home/user/p02data/v11/used.json"))); r = sb_rights.rights([x for x in u if x not in own])
print("clips", len(u), "propios", len(own), "repetidos", {x for x in u if u.count(x) > 1}, "ya usados", used & set(u), "sin permiso", {k: v for k, v in r.items() if v != "OK"})
