"""V8 pilot D "DISCIPLINE" — original 3D animation (Blender/Cycles CPU + numpy wave simulation). No stock, no templates.
python path3d.py <out_dir> <first> <last> [step] [scale%] [spp] [world]     24 fps, frames 0..431 (18 s)
Metaphor: a black sea with no path. MOTIVATION runs with a blazing flare; the stones sink behind it and the flare dies.
DISCIPLINE walks with a small lamp; every step raises a stone that STAYS lit. Storm, fall, stand up. Crane: the path it built → dawn."""
import math, random, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); A = sys.argv[2:] + [None] * 5
F0, F1, STEP, SC, SPP = int(A[0]), int(A[1]), int(A[2] or 1), int(A[3] or 50), int(A[4] or 24)
random.seed(3); rng = np.random.default_rng(3)
CUT = [0, 84, 168, 246, 306, 432]; LS, XR = .78, 1.75
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .05
c.use_denoising = True; c.max_bounces = 4; c.glossy_bounces = 3; c.diffuse_bounces = 1; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, SC, 24
r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
S = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a))))
mix = lambda a, b, q: a + (b - a) * q

# --- materials
def mat(n, base, rough=.5, metal=0, emit=None, es=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    return m
FIGD = mat("figD", (.62, .58, .52), .75); FIGM = mat("figM", (.55, .54, .56), .6); ROCK = mat("rock", (.045, .045, .05), .45); METAL = mat("metal", (.05, .04, .03), .35, 1)
nt = ROCK.node_tree; no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 9; bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .5; nt.links.new(no.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
def emat(n):                                       # emission driven by the object's colour (rgb) and alpha (strength)
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); e = t.nodes.new("ShaderNodeEmission"); i = t.nodes.new("ShaderNodeObjectInfo")
    t.links.new(i.outputs["Color"], e.inputs[0]); t.links.new(i.outputs["Alpha"], e.inputs[1]); t.links.new(e.outputs[0], o.inputs[0]); return m
GLOW = emat("glow")

# --- world: night gradient + dawn band (dawn in 0..1)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]
tc = t.nodes.new("ShaderNodeTexCoord"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); cr = t.nodes.new("ShaderNodeValToRGB"); mr = t.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.05; mr.inputs[2].default_value = .75
t.links.new(tc.outputs["Generated"], sx.inputs[0]); t.links.new(sx.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], cr.inputs[0])
el = cr.color_ramp.elements; el[0].position = 0; el[1].position = 1; E2 = el.new(.07); E3 = el.new(.24)
gd = t.nodes.new("ShaderNodeMath"); gd.operation = "MAXIMUM"; gd.inputs[1].default_value = 0; t.links.new(sx.outputs[1], gd.inputs[0])   # dawn only ahead (+Y)
pw = t.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 6; t.links.new(gd.outputs[0], pw.inputs[0])
dw = t.nodes.new("ShaderNodeValToRGB"); d0 = dw.color_ramp.elements; d0[0].position = 0; d0[0].color = (1, .42, .10, 1); d0[1].position = .42; d0[1].color = (0, 0, 0, 1); dm = d0.new(.14); dm.color = (.42, .11, .045, 1); t.links.new(mr.outputs[0], dw.inputs[0])
ml = t.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; t.links.new(pw.outputs[0], ml.inputs[0])
mx = t.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "ADD"; t.links.new(ml.outputs[0], mx.inputs[0]); t.links.new(cr.outputs[0], mx.inputs[1]); t.links.new(dw.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], bg.inputs[0])
def sky(dawn, storm):
    k = 1 - .45 * storm
    for e, col in zip((el[0], E2, E3, cr.color_ramp.elements[-1]), ((.030, .052, .085), (.024, .043, .075), (.010, .018, .036), (.002, .004, .010))): pass
    for p, col in ((0, (.030, .052, .085)), (.07, (.024, .043, .075)), (.24, (.010, .018, .036)), (1, (.002, .004, .010))):
        e = min(cr.color_ramp.elements, key=lambda e: abs(e.position - p)); e.color = (*[v * k for v in col], 1)
    ml.inputs[1].default_value = dawn

# --- water: real-time 2-D wave equation → bump image (window follows the action); far field = procedural noise
RES, WIN = 640, 14.0; img = bpy.data.images.new("h", RES, RES, float_buffer=True, is_data=True); H = np.zeros((RES, RES), np.float32); HV = H.copy()
bpy.ops.mesh.primitive_plane_add(size=2000); sea = bpy.context.object; W_ = bpy.data.materials.new("sea"); W_.use_nodes = True; t = W_.node_tree; b = t.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (.004, .008, .012, 1); b.inputs["Roughness"].default_value = .06; b.inputs["IOR"].default_value = 1.45; b.inputs["Specular IOR Level"].default_value = .8
geo = t.nodes.new("ShaderNodeNewGeometry"); mp = t.nodes.new("ShaderNodeMapping"); mp.vector_type = "TEXTURE"; mp.inputs[3].default_value = (WIN, WIN, 1); im = t.nodes.new("ShaderNodeTexImage"); im.image = img; im.extension = "CLIP"; im.interpolation = "Cubic"
t.links.new(geo.outputs["Position"], mp.inputs[0]); t.links.new(mp.outputs[0], im.inputs[0])
nz = t.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = .9; nz.inputs["Detail"].default_value = 4; t.links.new(geo.outputs["Position"], nz.inputs["Vector"])
b1 = t.nodes.new("ShaderNodeBump"); b1.inputs["Distance"].default_value = .10; b2 = t.nodes.new("ShaderNodeBump"); b2.inputs["Distance"].default_value = .16; b2.inputs["Strength"].default_value = 1
t.links.new(nz.outputs[0], b1.inputs["Height"]); t.links.new(im.outputs[0], b2.inputs["Height"]); t.links.new(b1.outputs[0], b2.inputs["Normal"]); t.links.new(b2.outputs[0], b.inputs["Normal"]); sea.data.materials.append(W_)
YY, XX = np.mgrid[0:RES, 0:RES].astype(np.float32)
def drop(x, y, cx, cy, amp, rad):
    px, py = (x - cx) / WIN * RES + RES / 2, (y - cy) / WIN * RES + RES / 2; R = int(rad / WIN * RES * 3) + 2
    x0, x1, y0, y1 = int(max(0, px - R)), int(min(RES, px + R)), int(max(0, py - R)), int(min(RES, py + R))
    if x1 > x0 and y1 > y0: H[y0:y1, x0:x1] += amp * np.exp(-((XX[y0:y1, x0:x1] - px) ** 2 + (YY[y0:y1, x0:x1] - py) ** 2) / (2 * (rad / WIN * RES) ** 2))
def wave(n=6):
    global H, HV
    for _ in range(n):
        L = np.roll(H, 1, 0) + np.roll(H, -1, 0) + np.roll(H, 1, 1) + np.roll(H, -1, 1) - 4 * H; HV = (HV + .23 * L) * .991; H = (H + HV) * .998

# --- stones (basalt slab + luminous seam)
def slab(k):
    n = 9; R = [.33 * (1 + random.uniform(-.13, .13)) for _ in range(n)]; vs, fs = [], []
    for z, s in ((.0, .90), (.018, .965), (-.03, 1.0), (-.10, .97), (-.5, .80)): vs += [(math.cos(6.2832 * i / n) * R[i] * s * 1.12, math.sin(6.2832 * i / n) * R[i] * s * .92, z) for i in range(n)]
    vs = [(x, y, .018 if j < n else (0 if j < 2 * n else z)) for j, (x, y, z) in enumerate(vs)]
    fs = [tuple(range(n))] + [(l * n + i, (l + 1) * n + i, (l + 1) * n + (i + 1) % n, l * n + (i + 1) % n) for l in range(4) for i in range(n)]
    m = bpy.data.meshes.new(f"slab{k}"); m.from_pydata(vs, [], fs); m.materials.append(ROCK); m.update()
    rs = [(math.cos(6.2832 * i / n) * R[i] * s * 1.12, math.sin(6.2832 * i / n) * R[i] * s * .92, z) for z, s in ((-.045, 1.012), (-.068, 1.012)) for i in range(n)]
    g = bpy.data.meshes.new(f"seam{k}"); g.from_pydata(rs, [], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]); g.materials.append(GLOW); g.update(); return m, g
VAR = [slab(k) for k in range(8)]
def obj(n, d): o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); return o
def lane(k):                                       # the path meanders far behind the last shot's end (k < 330)
    d = max(0, 322 - k); a = S(0, 60, d); return a * (4.2 * math.sin(d * .047) + 2.2 * math.sin(d * .019 + .4))
class Stone:
    def __init__(s, k): m, g = VAR[k % 8]; s.a, s.b = obj("s", m), obj("g", g); s.a.rotation_euler = s.b.rotation_euler = (0, 0, k * 2.4)
    def set(s, x, y, z, col, e):
        for o in (s.a, s.b): o.location = (x, y, z); o.hide_render = z < -.35
        s.b.color = (*col, e); s.b.hide_render = z < -.35 or e < .02
WS = [Stone(k) for k in range(340)]; RS = [Stone(k) for k in range(40)]
WARM, RED = (1, .50, .14), (1, .10, .05)

# --- figures: capsules → voxel remesh (one seamless body), rebuilt every frame
def caps(P, a, b, ra, rb, seg=12):
    a, b = Vector(a), Vector(b); d = b - a; L = max(d.length, 1e-4); d /= L; u = d.orthogonal().normalized(); v = d.cross(u); vs, fs = P; o = len(vs); rings = []
    for q in (-90, -50, -20, 0): rings.append((a + d * ra * math.sin(math.radians(q)), ra * math.cos(math.radians(q))))
    for q in (0, 20, 50, 90): rings.append((b + d * rb * math.sin(math.radians(q)), rb * math.cos(math.radians(q))))
    for p, rr in rings:
        for i in range(seg): th = 6.28318 * i / seg; vs.append(p + (u * math.cos(th) + v * math.sin(th)) * max(rr, .002))
    n = len(rings); fs += [(o + l * seg + i, o + l * seg + (i + 1) % seg, o + (l + 1) * seg + (i + 1) % seg, o + (l + 1) * seg + i) for l in range(n - 1) for i in range(seg)]; fs += [tuple(o + i for i in range(seg))[::-1], tuple(o + (n - 1) * seg + i for i in range(seg))]
def ik(h, f, l1, l2, fwd):
    h, f = Vector(h), Vector(f); d = f - h; D = min(d.length, (l1 + l2) * .999); u = d.normalized(); a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); q = math.sqrt(max(l1 * l1 - a * a, 0)); fw = Vector(fwd); fw = (fw - u * fw.dot(u)).normalized(); return h + u * a + fw * q
class Fig:
    def __init__(s, n, m):
        s.me = bpy.data.meshes.new(n); s.o = obj(n, s.me); s.me.materials.append(m); s.m = m
        q = s.o.modifiers.new("r", "REMESH"); q.mode = "VOXEL"; q.voxel_size = .016; q.use_smooth_shade = True; q = s.o.modifiers.new("s", "SMOOTH"); q.factor = .6; q.iterations = 6
    def put(s, P): s.me.clear_geometry(); s.me.from_pydata([tuple(v) for v in P[0]], [], P[1]); s.me.update()
def feet(st, L, lat, lift, x0, duty=.86):
    """gait on stones: foot k lands on stone k at st=k; swings from k-2 during [k-duty, k]"""
    k = math.floor(st); u = st - k; res = {}
    for j in (k + 1, k):
        side = -1 if j % 2 else 1
        if j == k + 1: q = S(1 - duty, 1, u); y = L * mix(j - 2, j, q); z = lift * math.sin(math.pi * q) ** 1.2; pitch = math.sin(2 * math.pi * q) * -.5
        else: y, z, pitch = L * j, 0, 0
        res[side] = (x0 + side * lat, y, z, pitch)
    return res
ZT = .115                                          # top of a raised stone over the water
def body(st, L, x0, run=0, drop_=0, lean=.05, hood=True, armR=None, head=0., sit=0.):
    P = ([], []); ft = feet(st, L, .075, .13 + .16 * run, x0); u = st - math.floor(st); y = L * (st - .5)
    hz = ZT + .90 - .025 * math.cos(2 * math.pi * u) * (1 + run) - .06 * run - drop_; tl = lean + .20 * run
    if sit: hz = mix(hz, ZT + .17, sit); y -= .15 * sit; tl = mix(tl, .55, sit)
    hip = Vector((x0, y, hz)); up = Vector((0, math.sin(tl), math.cos(tl))); sh = hip + up * .50; hd = sh + up * .20 + Vector((0, math.sin(tl + head) * .05 + .02, 0)); sw = math.sin(math.pi * (st + .5)) * (-1 if math.floor(st) % 2 else 1) if False else math.cos(math.pi * st)
    for sd in (-1, 1):
        fx, fy, fz, pi = ft[sd]
        if sit: fx, fy, fz = mix(fx, x0 + sd * .12, sit), mix(fy, y + .52, sit), mix(fz, 0, sit); pi = 0
        an = Vector((fx, fy - .03, ZT + fz + .085)); h = hip + Vector((sd * .085, 0, 0)); kn = ik(h, an, .44, .43, (0, 1, .25)); caps(P, h, kn, .082, .058); caps(P, kn, an, .056, .04)
        toe = an + Vector((0, .15 * math.cos(pi), -.05 + .15 * math.sin(pi))); caps(P, an + Vector((0, -.03, -.045)), toe, .036, .03)
    caps(P, hip + Vector((0, 0, -.02)), hip + up * .28, .125, .125); caps(P, hip + up * .28, sh, .13, .125); caps(P, sh + Vector((-.13, 0, -.02)), sh + Vector((.13, 0, -.02)), .075, .075); caps(P, sh, hd, .055, .055)
    caps(P, hd + Vector((0, 0, .02)), hd + Vector((0, .02, .075)), .098, .105)
    hands = {}
    for sd in (-1, 1):
        a = sh + Vector((sd * .19, 0, -.03)); g = armR if sd == 1 and armR is not None else None
        if g is None:
            q = -sd * sw * (.45 + .5 * run); han = a + Vector((sd * .05, math.sin(q) * .5 + .05 + .10 * run, -.50 + abs(q) * .10 + .22 * run))
            if sit: han = Vector((x0 + sd * .10, y + .36, mix(han.z, ZT + .44, sit)))
        else: han = sh + Vector(g)
        el_ = ik(a, han, .29, .27, (sd * .3, -1, -.35)); caps(P, a, el_, .055, .042); caps(P, el_, han, .040, .034); caps(P, han, han + (han - el_).normalized() * .06, .036, .03); hands[sd] = han
    if hood:                                       # travelling cloak: a deforming cone that follows both legs + pointed hood
        vs, fs = P; o = len(vs); n = 28; ry = [ft[s_][1] - y for s_ in (-1, 1)]; ry = (max(ry), min(ry))
        for l in range(9):
            q = l / 8; cc = sh.lerp(hip, min(1, q * 2)) + Vector((0, 0, -.60 * max(0, q - .5) * 2 * (1 - .75 * min(1, drop_ * 2.4)))); R = mix(.14, .30, q ** .9)
            for i in range(n):
                th = 6.28318 * i / n; cx, sy = math.cos(th), math.sin(th); ext = (max(0, ry[0]) * .72 if sy > 0 else max(0, -ry[1]) * .80) * q ** 1.6; fold = 1 + .06 * q * math.sin(th * 7 + 2.0) ; bw = -.10 * q * q * (1 + .5 * math.sin(st * 3.14 + th))
                vs.append(cc + Vector((cx * (R + .03) * fold, sy * (R * .82 + ext * .72) * fold + (bw if sy < .2 else bw * .3), .03 * q * math.sin(th * 3 + st * 3.1))))
        fs += [(o + l * n + i, o + (l + 1) * n + i, o + (l + 1) * n + (i + 1) % n, o + l * n + (i + 1) % n) for l in range(8) for i in range(n)]; fs += [tuple(o + i for i in range(n)), tuple(o + 8 * n + i for i in range(n))[::-1]]
        caps(P, hd + Vector((0, .0, .045)), hd + Vector((0, -.13, .135)), .142, .035); caps(P, sh + Vector((0, -.01, .0)), hd + Vector((0, -.02, .0)), .185, .125)
    return P, hands, hip, hd
DIS, MOT = Fig("dis", FIGD), Fig("mot", FIGM)

# --- lamp, flare, sun, sparks, rain
def light(n, col, rad): l = bpy.data.lights.new(n, "POINT"); l.color = col; l.shadow_soft_size = rad; return obj(n, l)
LL, FL = light("lamp", (1, .55, .20), .05), light("flare", (1, .16, .08), .06)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.052, segments=20, ring_count=12); LB = bpy.context.object; LB.data.materials.append(GLOW)
bpy.ops.mesh.primitive_torus_add(major_radius=.062, minor_radius=.007); L1 = bpy.context.object; L1.data.materials.append(METAL); bpy.ops.mesh.primitive_torus_add(major_radius=.05, minor_radius=.007); L2 = bpy.context.object; L2.data.materials.append(METAL)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, segments=16, ring_count=10); FB = bpy.context.object; FB.data.materials.append(GLOW); bpy.ops.mesh.primitive_cylinder_add(radius=.016, depth=.34); FS = bpy.context.object; FS.data.materials.append(METAL)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32); SUN = bpy.context.object; SUN.data.materials.append(GLOW)
spm = bpy.data.meshes.new("sp"); SPK = obj("sp", spm); spm.materials.append(GLOW); rm = bpy.data.meshes.new("rn"); RN = obj("rn", rm); rm.materials.append(GLOW)
rim = bpy.data.lights.new("rim", "AREA"); rim.shape = "RECTANGLE"; rim.size = 6; rim.size_y = 3; rim.color = (.45, .65, 1); RIM = obj("rim", rim); RIM.visible_glossy = False
cam = bpy.data.cameras.new("c"); CAM = obj("c", cam); sc.camera = CAM; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.clip_end = 3000
def quads(me, segs, wd):
    vs, fs = [], []
    for a, b in segs:
        d = (b - a); s_ = d.cross(Vector((.3, 1, .1))).normalized() * wd; s2 = d.cross(s_).normalized() * wd; o = len(vs); vs += [a + s_, a - s_ * .5 + s2, a - s_ * .5 - s2, b]; fs += [(o, o + 1, o + 3), (o + 1, o + 2, o + 3), (o + 2, o, o + 3), (o, o + 2, o + 1)]
    me.clear_geometry(); me.from_pydata([tuple(v) for v in vs], [], fs); me.update()
SPS = [(rng.uniform(0, 14), rng.normal(0, .5), rng.normal(-.9, .5), rng.uniform(.6, 2.0), rng.uniform(5, 12)) for _ in range(70)]
RAIN = rng.uniform(0, 1, (1300, 3))
def look(p, q, lens): CAM.location = p; CAM.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.lens = lens
fl = lambda f, a=.10, s_=0: 1 + a * math.sin(f * 1.7 + s_) + a * .7 * math.sin(f * 2.9 + 1 + s_)

# --- choreography. returns everything that depends on the frame
def state(f):
    sh = max(i for i in range(5) if f >= CUT[i]); g = f - CUT[sh]; s = dict(sh=sh, g=g, rain=0, dawn=.0, kneel=0, sit=0, flare=1.0, lamp=1.0, run=1, lean=.05)
    if sh == 0: s.update(w=100 + g / 13., r=(LS * 101.2 + 14.0 * g / 84) / 1.12, dawn=.03)
    if sh == 1: q = min(1, g / 46); rr = 6.2 * (q - q * q * .42) / .58; s.update(w=108 + g / 13., r=112 + rr, dawn=.02); s["r"] = min(s["r"], 118.0) if g > 46 else s["r"]; s["run"] = 1 - S(26, 46, g); s["sit"] = S(50, 72, g); s["flare"] = (1 - .55 * S(16, 40, g)) * (1 - S(44, 58, g)) * (1 if g < 20 else (.55 + .45 * abs(math.sin(g * 1.9))))
    if sh == 2: q = g / 13.; p = S(26, 30, g); a = 26 / 13.; s["w"] = 150 + (q if g < 26 else (a if g < 56 else a + (g - 56) / 13.)); s["kneel"] = S(26, 33, g) * (1 - S(45, 57, g)); s.update(rain=1, lean=.16 + .35 * s["kneel"], lamp=1 - .82 * S(26, 32, g) * (1 - S(44, 54, g)), r=-99)
    if sh == 3: s.update(w=172.6 + g / 13., r=(LS * 175.3) / 1.12, run=0, sit=1, flare=0, dawn=.10)
    if sh == 4: s.update(w=318 + g / 13., r=-99, dawn=S(10, 110, g))
    return s
def render(f, img_out=True):
    global H, HV
    s = state(f); sh, g, w_, y = s["sh"], s["g"], s["w"], 0; sky(s["dawn"], s["rain"]); wy = LS * (w_ - .5); ry = 1.12 * (s["r"] - .5); L_ = 1.12
    cy = {0: wy + 2, 1: 1.12 * 117, 2: wy, 3: wy + .5, 4: wy - 2}[sh]; s["cy"] = cy
    cx = {0: .6, 1: .9, 2: 0, 3: .6, 4: 0}[sh]
    # stones D: rise just before the step, flash, stay lit
    for k, st in enumerate(WS):
        a = w_ - k + 0.0; x = lane(k) if sh == 4 else 0; yy = LS * k
        up = S(-.75, -.18, a); e = 0 if a < -.7 else 1.1 + 7 * math.exp(-max(0, a) * 1.3) * S(-.6, 0, a); z = -.42 + .52 * up + (.02 * math.sin(a * 9) * math.exp(-a * 2.2) if a > 0 else 0)
        if a < 3.2 and abs(yy - cy) < 7 and -.75 < a < -.1 and img_out is not None: drop(x, yy, cx, cy, .05, .22)
        if sh == 4: e *= 1.0 + 1.9 * S(4, 40, a)
        st.set(x, yy, z, WARM, e)
    for j, st in enumerate(RS):                    # stones M: appear under each stride, sink right after
        k = j + int(s["r"]) - 20; a = s["r"] - k; hold = 99 if (s["sit"] > 0 or sh == 1 and k >= 117) and k >= math.floor(s["r"]) - 0 else 1.1
        up = S(-.8, -.2, a) * (1 - S(hold, hold + 1.6, a)); yy = 1.12 * k
        if s["r"] < 0: up = 0
        if 0 < up < 1 and abs(yy - cy) < 7: drop(XR, yy, cx, cy, .035, .2)
        st.set(XR + .02 * math.sin(k * 5), yy, -.42 + .52 * up, RED, 3.0 * up * s["flare"])
    # figures
    lift = .10 * s["kneel"]; PD, hd, hip, head = body(w_, LS, 0 if sh < 4 else 0, 0, .40 * s["kneel"], s["lean"], True, (.27, .30 - .1 * s["kneel"], -.24 + .02 * math.sin(math.pi * 2 * w_)), .5 * s["kneel"]); DIS.put(PD); s["hd"] = tuple(head)
    lp = hd[1] + Vector((.0, .05, -.17 + .012 * math.sin(6.28 * w_))); LB.location = lp; L1.location = lp + Vector((0, 0, .055)); L2.location = lp - Vector((0, 0, .055)); LL.location = lp; k = s["lamp"] * fl(f, .04 + .12 * s["rain"]); LB.color = (1, .60, .24, 34 * k); LL.data.energy = 26 * k * (1.5 if sh == 3 else 1)
    vis = s["r"] > 0; MOT.o.hide_render = FB.hide_render = FS.hide_render = not vis
    if vis:
        ar = Vector((.12, .22, .50)).lerp(Vector((.16, .34, -.34)), S(.2, 1, s["sit"]) if s["sit"] else 0); PM, hm, hipm, hm2 = body(s["r"], 1.12 if s["run"] > .02 else 1.12, XR, s["run"], 0, .05, False, ar, .6 * s["sit"], s["sit"])
        if sh == 3: pass
        MOT.put(PM); s["hm"] = tuple(hm2); q = Vector((.02, .25, 1)).normalized().lerp(Vector((.1, .8, -.55)), s["sit"]).normalized(); FS.location = hm[1] + q * .15; FS.rotation_euler = q.to_track_quat("Z", "Y").to_euler(); tip = hm[1] + q * .33; FB.location = tip; k = s["flare"] * fl(f, .2); FB.color = (1, .22, .10, 90 * k); FL.location = tip; FL.data.energy = 95 * k
        seg = []
        for a0, vx, vy, vz, lf in SPS:
            a = (f + a0 * 3) % 14
            if a < lf and s["flare"] > .15 * a0 / 3: tt = a / 24; p = tip + Vector((vx * tt, vy * tt - .1, vz * tt * s["flare"] - 4.9 * tt * tt)); v = Vector((vx, vy - 2 * s["run"], vz - 9.8 * tt)) * .022; seg.append((p, p + v))
        quads(spm, seg, .005) if seg else spm.clear_geometry(); SPK.color = (1, .42, .16, 40)
    else: FL.data.energy = 0; spm.clear_geometry(); s["hm"] = None
    SPK.hide_render = not vis
    # rain
    if s["rain"]:
        seg = []
        for a, b_, c_ in RAIN: z = 4.5 - ((c_ * 4.5 + f * .42 * (1 + .2 * a)) % 4.5); p = Vector((mix(-1.3, 5, a), cy + mix(-3.5, 3.5, b_), z)); seg.append((p, p + Vector((.02, -.05, .20))))
        quads(rm, seg, .0016); RN.color = (.45, .60, .85, .55); RN.hide_render = False
        for _ in range(26): drop(cx + rng.uniform(-6, 6), cy + rng.uniform(-6, 6), cx, cy, .05, .05)
    else: RN.hide_render = True
    # sun
    SUN.location = (0, LS * 330 + 900, mix(-75, -6, S(20, 125, g))) if sh == 4 else (0, 0, -500); SUN.scale = (62,) * 3; SUN.color = (1, .52, .16, 5.5)
    # cameras
    if sh == 0: q = S(0, 84, g); look((mix(2.7, 1.5, q), LS * 100 + mix(5.6, 7.6, q), mix(.55, .85, q)), (mix(1.0, .1, S(16, 62, g)), LS * 100 + mix(1.0, 3.2, q), mix(1.12, .98, q)), mix(38, 46, q)); RIM.location = (-3, wy - 6, 5); tgt = (0, wy, 1); rim.energy = 260
    if sh == 1: q = S(0, 84, g); ye = 1.12 * 117.5; look((XR + mix(.75, 1.15, q), ye + mix(3.9, 3.0, q), mix(.75, .62, q)), (XR - mix(.1, .55, q), ye - .3, mix(1.10, .62, q)), 38); RIM.location = (4, ye - 5, 4.5); tgt = (XR, ye, 1); rim.energy = 190
    if sh == 2: q = g / 78; y0 = LS * 151.8; look((-3.3 + .5 * S(20, 60, g), y0 + mix(1.6, 1.0, q), .55 + .1 * q), (.1, mix(wy, y0, .55), mix(.98, .84, s["kneel"])), 40); RIM.location = (4, y0 - 2.5, 4.5); tgt = (0, y0, .8); rim.energy = 330
    if sh == 3: q = g / 60; yr = LS * 175.3; look((4.3 - .35 * q, yr + 3.5 - .2 * q, .62), (.86, yr + .1 + .25 * q, .86), 40); RIM.location = (-3, yr - 5, 4); tgt = (1, yr, .8); rim.energy = 110
    if sh == 4: q = S(0, 112, g); e = q * q * (3 - 2 * q); back = mix(3.0, 46, e ** 1.5); look((mix(.55, 5.5, S(.2, 1, q)), wy - back, mix(1.25, 17, e ** 1.55)), (0, wy + mix(6, 46, e), mix(1.32, 1.5, e)), mix(42, 40, q)); RIM.location = (-4, wy - 1, 5); tgt = (0, wy, 1); rim.energy = 90 * (1 - q)
    RIM.rotation_euler = (Vector(tgt) - RIM.location).to_track_quat("-Z", "Y").to_euler()
    nz.inputs["W"].default_value = f * .022; b1.inputs["Strength"].default_value = .55 if s["rain"] else (.30 if sh < 4 else .22); mp.inputs[1].default_value = (cx - WIN / 2, cy - WIN / 2, 0)
    wave(); return s
def upload(): px = np.empty((RES, RES, 4), np.float32); ed = np.minimum(np.minimum(XX, RES - 1 - XX), np.minimum(YY, RES - 1 - YY)) / 60; px[..., 0] = px[..., 1] = px[..., 2] = H * np.clip(ed, 0, 1); px[..., 3] = 1; img.pixels.foreach_set(px.ravel()); img.update()
prev = None
def shift(cy):                                     # keep the simulated window attached to the world when it moves
    global H, HV, prev
    if prev is not None:
        d = (cy - prev[0]) / WIN * RES + prev[1]; n = int(round(d)); prev = (cy, d - n)
        if abs(n) < RES: H = np.roll(H, -n, 0); HV = np.roll(HV, -n, 0); (H.__setitem__, HV.__setitem__)
    else: prev = (cy, 0.)
if __name__ == "__main__":
    import json
    from bpy_extras.object_utils import world_to_camera_view as wv
    lab = {}
    for f in range(F0, F1 + 1, STEP):
        p = out / f"f{f:04d}.png"
        if p.exists() and STEP == 1: continue
        warm = 26 if (f == F0 or f in CUT or STEP > 1) else 0        # run the water in before each cut
        if warm: H[:] = 0; HV[:] = 0; prev = None
        lo = max([c_ for c_ in CUT if c_ <= f])
        for j in range(warm, 0, -1): s = render(max(lo, f - j)); shift(s["cy"])
        s = render(f); shift(s["cy"]); upload(); bpy.context.view_layer.update()
        lab = {k: [round(v, 4) for v in wv(sc, CAM, Vector(s[k]) + Vector((0, 0, .32)))] for k in ("hd", "hm") if s.get(k)}; (out / f"f{f:04d}.json").write_text(json.dumps(lab))
        r.filepath = str(p); bpy.ops.render.render(write_still=True); print("done", f, flush=True)
