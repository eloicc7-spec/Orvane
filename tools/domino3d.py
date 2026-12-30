"""V12-D "DOMINO" · original 3D animation (Blender/Cycles CPU, bpy). No stock, no templates.
python domino3d.py <out_dir> <first> <last> [step] [scale%] [spp]      24 fps, frames 0..NF-1; --plan prints the timing only
Metaphor: a 7 cm gold tile tips over and each one pushes the next, 1.45x taller, until the last one, a 6 m door, falls and lets the light in.
Motion is a solved 2-D contact problem (inverted pendulums that rest on the next tile). Human mesh: MakeHuman (CC0), same as shell3d.py."""
import math, sys
from pathlib import Path
import numpy as np
H = np.array([.07 * 1.45 ** i for i in range(13)]); TH = .14 * H; N = len(H); G = 9.81
P = np.zeros(N)                                                                       # x of each front bottom edge (the pivot)
for i in range(1, N): P[i] = P[i - 1] + .45 * H[i - 1] + TH[i]
def limit(i, phi):                                                                    # largest tilt of tile i that does not cut tile i+1 tilted by phi
    lo, hi = 0.0, math.pi / 2; f = lambda q: (P[i] + H[i] * math.sin(q) - P[i + 1]) * math.cos(phi) - H[i] * math.cos(q) * math.sin(phi) + TH[i + 1]
    if f(hi) <= 0: return hi
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) <= 0 else (lo, m)
    return lo
def solve(dt=1 / 960, T=9):
    a = np.zeros(N); w = np.zeros(N); on = [False] * N; hit = [None] * N; on[0] = True; w[0] = 1.2; hit[0] = 0; out = []
    for k in range(int(T / dt)):
        out.append(a.copy())
        for i in range(N - 1, -1, -1):
            if not on[i]: continue
            w[i] += dt * 1.5 * G / H[i] * (math.sin(a[i]) + .05); a[i] += w[i] * dt; m = limit(i, a[i + 1]) if i < N - 1 else math.pi / 2
            if a[i] >= m:
                if i < N - 1 and not on[i + 1]: on[i + 1] = True; hit[i + 1] = k * dt; w[i + 1] = max(.35 * w[i] * H[i] / H[i + 1], .10)
                a[i] = m; w[i] = 0 if i == N - 1 else min(w[i], 1.2 * w[i + 1] * H[i + 1] / H[i])
    return np.array(out), hit, dt
SIM, HIT, DT = solve(); END = next(k for k in range(len(SIM)) if SIM[k, -1] >= math.pi / 2 - 1e-6) * DT
# shots: frames → physical time. (first frame, last frame, t0, t1, gamma)
SH = [(0, 34, 0.0, HIT[2] + .02, 1.5), (34, 96, HIT[1], HIT[8] + .10, 1.0), (96, 142, HIT[8] + .02, HIT[11] - .05, 1.0), (142, 214, HIT[11] - .12, END, 1.0), (214, 290, END, END + 1, 1)]; NF = 290
def tau(f):
    for s, (a, b, t0, t1, g) in enumerate(SH):
        if a <= f < b: return s, t0 + (t1 - t0) * ((f - a) / (b - a)) ** g, (f - a) / (b - a)
if "--plan" in sys.argv: print("hits", [round(h, 2) for h in HIT], "end", round(END, 2)); print("x", P.round(2)); print("h", H.round(2)); print("rest", np.degrees(SIM[-1]).round()); sys.exit()
import json, bpy
from mathutils import Vector, Matrix
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); A = sys.argv[2:] + [None] * 5; F0, F1, STEP, SC, SPP = int(A[0]), int(A[1]), int(A[2] or 1), int(A[3] or 50), int(A[4] or 24)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True
c.max_bounces = 5; c.glossy_bounces = 4; c.diffuse_bounces = 2; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 14; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, SC, 24; r.image_settings.file_format = "PNG"; r.use_motion_blur = True; r.motion_blur_shutter = .45; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
S = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a)))); mix = lambda a, b, q: a + (b - a) * q
def obj(n, d): o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); return o
def nd(t, k, **kw):
    n = t.nodes.new("ShaderNode" + k)
    for a, b in kw.items(): n.inputs[a.replace("_", " ")].default_value = b
    return n
def mat(n, base, rough, metal=0, scale=0, strength=.3, dist=.01):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if scale:
        tc = nd(t, "TexCoord"); q = nd(t, "TexNoise", Scale=scale, Detail=8, Roughness=.6); u = nd(t, "Bump", Strength=strength, Distance=dist); t.links.new(tc.outputs["Generated"], q.inputs["Vector"]); t.links.new(q.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
        rr = nd(t, "MapRange", To_Min=rough * .7, To_Max=min(1, rough * 1.5)); t.links.new(q.outputs[0], rr.inputs[0]); t.links.new(rr.outputs[0], b.inputs["Roughness"])
    return m
STONE = mat("stone", (.022, .023, .027), .34, 0, 7, .35, .02); GOLD = mat("gold", (1, .60, .20), .20, 1, 9, .10, .01); WALL = mat("wall", (.02, .02, .023), .55, 0, 10, .5, .03); FLOOR = mat("floor", (.008, .009, .012), .16, 0, 0); MANM = mat("man", (.012, .011, .012), .6)
t = FLOOR.node_tree; b = t.nodes["Principled BSDF"]; ge = nd(t, "NewGeometry"); q = nd(t, "TexNoise", Scale=1.7, Detail=6); t.links.new(ge.outputs["Position"], q.inputs["Vector"]); rr = nd(t, "MapRange", To_Min=.07, To_Max=.34); t.links.new(q.outputs[0], rr.inputs[0]); t.links.new(rr.outputs[0], b.inputs["Roughness"])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.0035, .0045, .007, 1)
bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(FLOOR)
def box(n, x0, x1, y0, y1, z0, z1, m, bev=0):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); [me.materials.append(q) for q in m]
    if len(m) > 1: me.polygons[0].material_index = 1                                   # face 0 = the rear face: gold, hidden from the front, revealed by the fall
    o = obj(n, me)
    if bev: q = o.modifiers.new("b", "BEVEL"); q.width = bev; q.segments = 3; q.harden_normals = False
    return o
T = [box(f"t{i}", -TH[i], 0, -.275 * H[i], .275 * H[i], 0, H[i], [GOLD, GOLD] if i == 0 else [STONE, GOLD], .018 * H[i] if i < N - 1 else .03) for i in range(N)]
for i, o in enumerate(T): o.location = (P[i], 0, 0)
xg = P[-1] - TH[-1]; hw = .275 * H[-1] + .03; gate = [box("gl", xg + .1, xg + .9, -40, -hw, 0, 16, [WALL]), box("gr", xg + .1, xg + .9, hw, 40, 0, 16, [WALL]), box("gt", xg + .1, xg + .9, -hw, hw, H[-1] + .03, 16, [WALL])]
# the light behind the door: a sky card and a low sun
me = bpy.data.meshes.new("sky"); me.from_pydata([(70, -80, -1), (70, 80, -1), (70, 80, 70), (70, -80, 70)], [], [(0, 1, 2, 3)]); SKY = obj("sky", me); m = bpy.data.materials.new("skym"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o_ = nd(t, "OutputMaterial"); e_ = nd(t, "Emission"); g_ = nd(t, "NewGeometry"); sp = nd(t, "SeparateXYZ"); mr = nd(t, "MapRange", From_Min=0, From_Max=40); cr = nd(t, "ValToRGB")
t.links.new(g_.outputs["Position"], sp.inputs[0]); t.links.new(sp.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], cr.inputs[0]); E = cr.color_ramp.elements; E[0].color = (1, .50, .14, 1); E[1].position = 1; E[1].color = (.10, .13, .26, 1); x = E.new(.16); x.color = (1, .36, .10, 1); x = E.new(.45); x.color = (.50, .22, .20, 1)
vm = nd(t, "VectorMath"); vm.operation = "DISTANCE"; vm.inputs[1].default_value = (70, 0, 5.2); ds = nd(t, "MapRange", From_Min=2.6, From_Max=3.0, To_Min=60, To_Max=0); gl = nd(t, "MapRange", From_Min=2.8, From_Max=26, To_Min=2.2, To_Max=0); gl.interpolation_type = "SMOOTHERSTEP"; ad = nd(t, "Math"); a2 = nd(t, "Math"); a2.inputs[1].default_value = .55
t.links.new(g_.outputs["Position"], vm.inputs[0]); t.links.new(vm.outputs["Value"], ds.inputs[0]); t.links.new(vm.outputs["Value"], gl.inputs[0]); t.links.new(ds.outputs[0], ad.inputs[0]); t.links.new(gl.outputs[0], ad.inputs[1]); t.links.new(ad.outputs[0], a2.inputs[0]); t.links.new(cr.outputs[0], e_.inputs[0]); t.links.new(a2.outputs[0], e_.inputs[1]); t.links.new(e_.outputs[0], o_.inputs[0]); me.materials.append(m)
L = bpy.data.lights.new("sun", "SUN"); L.energy = 9; L.angle = .02; L.color = (1, .62, .28); SUN = obj("sun", L); SUN.rotation_euler = Vector((-1, 0, -.135)).to_track_quat("-Z", "Y").to_euler()
def area(n, size, col): d = bpy.data.lights.new(n, "AREA"); d.size = size; d.color = col; return obj(n, d)
KEY, RIM, FIL = area("k", 1, (.72, .82, 1)), area("r", 1, (1, .70, .38)), area("f", 1, (.7, .8, 1))
def aim(o, p, q): o.location = p; o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
src = (Path(__file__).parent / "shell3d.py").read_text(); ns = dict(MH=Path("/home/user/p02data/v9/mh"), np=np, json=json, math=math, Vector=Vector, Matrix=Matrix, bpy=bpy, obj=obj, BODY=MANM); exec(src[src.index("def man():"):src.index("MAN, MP = man()")], ns); MAN, _ = ns["man"](); MAN.location = (16, 0, .72); box('step', 15.2, 17.5, -1.6, 1.6, 0, .85, [WALL]); MAN.rotation_euler = (0, 0, math.pi / 2)
CAM = obj("cam", bpy.data.cameras.new("cam")); sc.camera = CAM; CAM.data.sensor_fit = "VERTICAL"; CAM.data.sensor_height = 24; CAM.data.dof.use_dof = True; CAM.data.clip_start = .005; CAM.data.clip_end = 500
def shot(f):
    s, tm, u = tau(f); x = float(np.interp(tm, np.arange(len(SIM)) * DT, np.arange(len(SIM)))); k = int(x); ang = SIM[k] * (1 - x + k) + SIM[min(k + 1, len(SIM) - 1)] * (x - k)
    sh = 0.0
    for i in range(N): T[i].rotation_euler = (0, float(ang[i]), 0)
    gone = s < 3
    for o in (SKY, SUN, *gate): o.hide_render = gone
    MAN.hide_render = s < 3; e = lambda q: q * q * (3 - 2 * q)
    if s == 0:                                                                        # macro: the small gold tile, black giants out of focus behind it
        cam = (mix(-.30, -.27, u), mix(-.20, -.175, u), mix(.085, .06, u)); tgt = (.045, .012, mix(.052, .04, u)); lens, fst, foc = 40, .9, P[0]; KE, RE, FE = 2.2, 3.4, 2.5; aim(KEY, (.25, -.75, .8), (.05, 0, .05)); aim(RIM, (-.42, .62, .24), (0, 0, .05)); KEY.data.size = .3; RIM.data.size = .34; aim(FIL, (-.9, -.1, 1.1), (.4, 0, .3)); FIL.data.size = .5
    elif s == 1:                                                                      # tracking alongside, the camera retreats as they grow
        i = float(np.interp(tm, HIT[:12], range(12))) + .25; h = .07 * 1.45 ** i; px = float(np.interp(i, range(N), P)); cam = (px - .2 * h, -3.5 * h, 1.45 * h); tgt = (px + .15 * h, 0, .60 * h); lens, fst, foc = 26, 2.8, px; aim(KEY, (px + 1.2 * h, -4.2 * h, 4.2 * h), (px + .5 * h, 0, h * .6)); aim(RIM, (px - 3.4 * h, 1.6 * h, 3.4 * h), (px, 0, h * .4)); KEY.data.size = 1.4 * h; RIM.data.size = 2.4 * h; KE, RE, FE = 720 * h * h, 1100 * h * h, 0
    elif s == 2:                                                                      # low, in front: they come down towards the lens
        cam = (P[10] + mix(1.0, 1.5, e(u)), -3.5, .28); tgt = (P[10] - .45, 0, mix(1.25, 1.75, e(u))); lens, fst, foc = 20, 4, P[10]; aim(KEY, (P[10] + 1.5, -5.5, 5), (P[10], 0, 1.5)); aim(RIM, (P[8] - 4.5, 1.5, 5.5), (P[10], 0, 1.3)); KEY.data.size = 1.6; RIM.data.size = 3.5; KE, RE, FE = 1900, 5200, 0
    else:                                                                             # from the first tile: the last door falls away and the light walks up the gold road
        q = (f - 142) / 148; cam = (mix(-4.6, -1.9, e(q)), 0, mix(1.55, 1.75, e(q))); tgt = (8, 0, mix(2.55, 2.3, e(q))); lens, fst, foc = 28, 8, 7; aim(KEY, (2, -6, 9), (6, 0, 1)); aim(RIM, (P[-1] - 1.6, 0, 9.5), (2, 0, .5)); KEY.data.size = 4; RIM.data.size = 5; fade = 1 - S(170, 205, f); KE, RE, FE = 260 * fade + 5, 260 + 900 * S(180, 214, f), 0
        a = float(ang[-1]); SUN.data.energy = 9; 
    j = lambda p: math.sin(f * p) * .5 + math.sin(f * p * 1.73 + 1) * .5
    hits = [i for i in range(1, N) if 0 <= tm - HIT[i] < .5] if s in (1, 2) else ([99] if s >= 3 and f >= 212 else []); sc_ = (.07 * 1.45 ** (float(np.interp(tm, HIT[:12], range(12)))) if s == 1 else 1)
    k_ = .010 * sc_ * (1 if s == 1 else 1.6) * sum(math.exp(-(tm - HIT[i]) * 16) for i in hits if i != 99) + (.10 * math.exp(-(f - 212) / 5) if 99 in hits else 0)      # each landing shakes the camera
    cam = (cam[0], cam[1] + k_ * j(2.1), cam[2] + k_ * j(2.9)); aim(CAM, cam, tgt); CAM.data.lens = lens; CAM.data.dof.aperture_fstop = fst; CAM.data.dof.focus_distance = max(.02, (Vector(cam) - Vector((foc, 0, tgt[2] * .8 if s < 3 else 1))).length); KEY.data.energy, RIM.data.energy, FIL.data.energy = KE, RE, FE
bpy.app.handlers.frame_change_pre.clear()
import time; t0 = time.time()
for f in range(F0, F1 + 1, STEP):
    p = out / f"{f:04d}.png"
    if p.exists(): continue
    p.touch()
    for g in (f, f + 1) if tau(f + 1) and tau(f)[0] == tau(f + 1)[0] else (f,):       # two keys per frame feed the motion blur
        shot(g)
        for o in (*T, CAM): o.keyframe_insert("rotation_euler", frame=g); o.keyframe_insert("location", frame=g)
    if g == f: sc.frame_set(f)
    shot(f); sc.frame_set(f); r.filepath = str(p); bpy.ops.render.render(write_still=True); print("f", f, round(time.time() - t0, 1), flush=True)
    for o in (*T, CAM): o.animation_data_clear()
