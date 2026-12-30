"""V9-D "DISCIPLINE — THE STONE" · original 3D animation (Blender/Cycles CPU, bpy). No stock, no templates.
python shell3d.py <out_dir> <first> <last> [step] [scale%] [spp]      24 fps, frames 0..455 (19 s)
Metaphor: one golden drop a day falls on a black monolith. Nothing happens. It keeps falling. One day the stone cracks, the gold runs
through it and the last drop opens it: a man was inside. Human mesh: MakeHuman base + targets (CC0), posed here."""
import json, math, random, sys
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, noise
from scipy.spatial import HalfspaceIntersection, ConvexHull, cKDTree
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); A = sys.argv[2:] + [None] * 5
F0, F1, STEP, SC, SPP = int(A[0]), int(A[1]), int(A[2] or 1), int(A[3] or 50), int(A[4] or 24)
MH = Path("/home/user/p02data/v9/mh"); random.seed(7); rng = np.random.default_rng(7); FPS = 24
CUT = [0, 54, 116, 204, 258, 330, 350, 456]          # 7 shots
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"
c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.max_bounces = 5; c.glossy_bounces = 4; c.diffuse_bounces = 2
c.sample_clamp_indirect = 3; c.sample_clamp_direct = 14; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, SC, FPS; r.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
S = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a)))); mix = lambda a, b, q: a + (b - a) * q
def obj(n, d): o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); return o
def N(t, k, **kw):
    n = t.nodes.new("ShaderNode" + k)
    for a, b in kw.items(): n.inputs[a.replace("_", " ")].default_value = b
    return n
def mat(n, base, rough=.5, metal=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; return m, m.node_tree, b
# --- materials
def studio(t, b, col, k, base, extra=None):                                            # soft boxes seen only in this material's reflections (floor and sky stay black)
    tc = N(t, "TexCoord"); sp = N(t, "SeparateXYZ"); t.links.new(tc.outputs["Reflection"], sp.inputs[0]); a = N(t, "ValToRGB"); e = a.color_ramp.elements; e[0].position = 0; e[1].position = 1
    e[0].color = (0, 0, 0, 1); e[1].color = (.05, .05, .05, 1)
    for p, v in ((.30, .0), (.40, .10), (.47, .02), (.60, .03), (.70, .95), (.80, .80), (.86, .02)): x = e.new(p); x.color = (v, v, v, 1)
    m = N(t, "MapRange", From_Min=-1, From_Max=1); t.links.new(sp.outputs[2], m.inputs[0]); t.links.new(m.outputs[0], a.inputs[0])
    n = N(t, "MapRange", From_Min=-.75, From_Max=.35, To_Min=1, To_Max=.12); t.links.new(sp.outputs[0], n.inputs[0]); q = N(t, "Math"); q.operation = "MULTIPLY"; t.links.new(a.outputs[0], q.inputs[0]); t.links.new(n.outputs[0], q.inputs[1])
    q2 = N(t, "Math"); q2.operation = "MULTIPLY_ADD"; q2.inputs[1].default_value = k; q2.inputs[2].default_value = base; t.links.new(q.outputs[0], q2.inputs[0]); mc = N(t, "MixRGB"); mc.blend_type = "MULTIPLY"; mc.inputs[0].default_value = 1; mc.inputs[1].default_value = (*col, 1); t.links.new(q2.outputs[0], mc.inputs[2])
    if extra: ad = N(t, "MixRGB"); ad.blend_type = "ADD"; ad.inputs[0].default_value = 1; t.links.new(mc.outputs[0], ad.inputs[1]); t.links.new(extra, ad.inputs[2]); mc = ad
    t.links.new(mc.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
ROCK, t, b = mat("rock", (.028, .028, .032), .42); tc = N(t, "TexCoord"); n1 = N(t, "TexNoise", Scale=14, Detail=8, Roughness=.62); n2 = N(t, "TexVoronoi", Scale=26); bu = N(t, "Bump", Strength=.55, Distance=.02); b2 = N(t, "Bump", Strength=.35, Distance=.008)
at = N(t, "Attribute"); at.attribute_name = "rest"                                     # noise fixed to the stone, not to the shard transform
for q in (n1, n2): t.links.new(at.outputs["Vector"], q.inputs["Vector"])
t.links.new(n1.outputs[0], bu.inputs["Height"]); t.links.new(n2.outputs[0], b2.inputs["Height"]); t.links.new(bu.outputs[0], b2.inputs["Normal"]); t.links.new(b2.outputs[0], b.inputs["Normal"])
rr = N(t, "MapRange", To_Min=.26, To_Max=.62); t.links.new(n1.outputs[0], rr.inputs[0]); t.links.new(rr.outputs[0], b.inputs["Roughness"])
GOLD, t, b = mat("gold", (1.0, .56, .17), .10, 1); b.inputs["Emission Color"].default_value = (1, .42, .08, 1); b.inputs["Emission Strength"].default_value = 1; studio(t, b, (1, .50, .13), .95, .05)
CORE = bpy.data.materials.new("core"); CORE.use_nodes = True; t = CORE.node_tree; t.nodes.clear(); o_ = N(t, "OutputMaterial"); e_ = N(t, "Emission"); e_.inputs[0].default_value = (1, .40, .07, 1); g_ = N(t, "NewGeometry"); vm = N(t, "VectorMath"); vm.operation = "DISTANCE"; vm.inputs[1].default_value = (0, -.2, 2.42)
mr = N(t, "MapRange", To_Min=1, To_Max=0); mu = N(t, "Math"); mu.operation = "MULTIPLY"; t.links.new(g_.outputs["Position"], vm.inputs[0]); t.links.new(vm.outputs["Value"], mr.inputs[0]); t.links.new(mr.outputs[0], mu.inputs[0]); t.links.new(mu.outputs[0], e_.inputs[1]); t.links.new(e_.outputs[0], o_.inputs[0])
BODY, t, b = mat("body", (.030, .026, .024), .24, .55); at = N(t, "Attribute"); at.attribute_name = "rest"; vo = N(t, "TexVoronoi", Scale=5.2); vo.feature = "DISTANCE_TO_EDGE"; nw = N(t, "TexNoise", Scale=6, Detail=4); ma = N(t, "MixRGB"); ma.inputs[0].default_value = .16
t.links.new(at.outputs["Vector"], nw.inputs["Vector"]); t.links.new(at.outputs["Vector"], ma.inputs[1]); t.links.new(nw.outputs[1], ma.inputs[2]); t.links.new(ma.outputs[0], vo.inputs["Vector"])
rp = N(t, "MapRange", From_Min=.003, From_Max=.0095, To_Min=1, To_Max=0); t.links.new(vo.outputs[0], rp.inputs[0]); sz = N(t, "SeparateXYZ"); t.links.new(at.outputs["Vector"], sz.inputs[0]); zr = N(t, "ValToRGB"); t.links.new(sz.outputs[2], N(t, "MapRange", From_Min=0, From_Max=2).inputs[0]); zm = t.nodes[-1]; t.links.new(zm.outputs[0], zr.inputs[0]); ze = zr.color_ramp.elements; ze[0].color = (1, 1, 1, 1); ze[1].color = (0, 0, 0, 1)
for pz, vz_ in ((.36, 1), (.41, 0), (.50, 0), (.54, 1), (.765, 1), (.80, 0)): x_ = ze.new(pz); x_.color = (vz_,) * 3 + (1,)
rz = N(t, "Math"); rz.operation = "MULTIPLY"; t.links.new(rp.outputs[0], rz.inputs[0]); t.links.new(zr.outputs[0], rz.inputs[1]); cm = N(t, "MixRGB"); cm.inputs[1].default_value = (.034, .029, .027, 1); cm.inputs[2].default_value = (1, .55, .16, 1); t.links.new(rz.outputs[0], cm.inputs[0]); t.links.new(cm.outputs[0], b.inputs["Base Color"])
em = N(t, "Math"); em.operation = "MULTIPLY"; t.links.new(rz.outputs[0], em.inputs[0]); ec = N(t, "MixRGB"); ec.blend_type = "MULTIPLY"; ec.inputs[0].default_value = 1; ec.inputs[1].default_value = (1, .40, .08, 1); t.links.new(em.outputs[0], ec.inputs[2]); studio(t, b, (.60, .72, .95), .10, 0, ec.outputs[0])
gb = N(t, "TexNoise", Scale=60, Detail=5); t.links.new(at.outputs["Vector"], gb.inputs["Vector"]); bb = N(t, "Bump", Strength=.10, Distance=.004); t.links.new(gb.outputs[0], bb.inputs["Height"]); t.links.new(bb.outputs[0], b.inputs["Normal"])
FLOOR, t, b = mat("floor", (.004, .005, .007), .05); b.inputs["Specular IOR Level"].default_value = .7; ge = N(t, "NewGeometry"); nf = N(t, "TexNoise", Scale=2.2, Detail=3); nf.noise_dimensions = "4D"; fb = N(t, "Bump", Strength=.10, Distance=.05); t.links.new(ge.outputs["Position"], nf.inputs["Vector"]); t.links.new(nf.outputs[0], fb.inputs["Height"]); t.links.new(fb.outputs[0], b.inputs["Normal"])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.0022, .0030, .0048, 1)
bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(FLOOR)
# --- the man (MakeHuman CC0): morph → pose (linear blend skinning) → centre
def man():
    V, F, g = [], [], ""
    for l in open(MH / "base.obj"):
        p = l.split()
        if not p: continue
        if p[0] == "v": V.append([float(q) for q in p[1:4]])
        elif p[0] == "g": g = p[1]
        elif p[0] == "f" and g in ("body", "helper-l-eye", "helper-r-eye"): F.append([int(q.split("/")[0]) - 1 for q in p[1:]])
    V = np.array(V)
    for f, k in (("caucasian-male-young.target", 1), ("universal-male-young-maxmuscle-averageweight.target", .85)):
        for l in open(MH / f):
            p = l.split()
            if len(p) == 4 and p[0].isdigit(): V[int(p[0])] += k * np.array([float(q) for q in p[1:]])
    sk = json.load(open(MH / "default.mhskel")); W = json.load(open(MH / "default_weights.mhw"))["weights"]; B = sk["bones"]; J = {k: V[v].mean(0) for k, v in sk["joints"].items()}
    head = {k: J[v["head"]] for k, v in B.items()}; tail = {k: J[v["tail"]] for k, v in B.items()}; R = {}
    for sd, sg in ((".L", 1), (".R", -1)):
        d = tail["lowerarm02" + sd] - head["upperarm01" + sd]; a = math.atan2(d[1], abs(d[0])); R["upperarm01" + sd] = Matrix.Rotation(sg * (math.radians(-80) - a), 3, "Z")
        R["lowerarm01" + sd] = Matrix.Rotation(sg * -.34, 3, "Z") @ Matrix.Rotation(-.10, 3, "X"); R["shoulder01" + sd] = Matrix.Rotation(sg * -.04, 3, "Z")
        for k in "2345":
            for j, an in ((1, .85), (2, 1.25), (3, .8)):
                q = f"finger{k}-{j}" + sd; dd = Vector(tail[q] - head[q]).normalized(); ax = dd.cross(Vector((0, 0, 1)) if j else dd).normalized(); R[q] = Matrix.Rotation(an, 3, Vector((0, 0, sg * -1)).cross(dd).cross(dd).normalized() if False else ax * 0 + Vector((0, 0, -sg)))
        R["finger1-2" + sd] = Matrix.Rotation(.5, 3, "Y"); R["upperleg01" + sd] = Matrix.Rotation(sg * .035, 3, "Z")
    R["neck02"] = Matrix.Rotation(-.10, 3, "X"); R["head"] = Matrix.Rotation(-.12, 3, "X"); R["spine02"] = Matrix.Rotation(-.05, 3, "X"); M = {}
    def world(k):
        if k in M: return M[k]
        p = B[k]["parent"]; h = Matrix.Translation(Vector(head[k])); m = h @ R.get(k, Matrix.Identity(3)).to_4x4() @ h.inverted(); M[k] = (world(p) @ m) if p else m; return M[k]
    acc = np.zeros_like(V); tot = np.zeros(len(V)); Vh = np.c_[V, np.ones(len(V))]
    for k, ws in W.items():
        m = np.array(world(k)); i = np.array([q[0] for q in ws]); q = np.array([q[1] for q in ws]); acc[i] += (Vh[i] @ m.T)[:, :3] * q[:, None]; tot[i] += q
    ok = tot > 1e-6; P = V.copy(); P[ok] = acc[ok] / tot[ok, None]
    us = sorted({i for f in F for i in f}); mp = {i: n for n, i in enumerate(us)}; P = P[us]; P = np.c_[P[:, 0], -P[:, 2], P[:, 1]] * .1; k = 1.86 / np.ptp(P[:, 2]); P *= k; P[:, 2] -= P[:, 2].min(); P[:, :2] -= (P[:, :2].max(0) + P[:, :2].min(0)) / 2
    me = bpy.data.meshes.new("man"); me.from_pydata(P.tolist(), [], [[mp[i] for i in f] for f in F]); at = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", P.astype(np.float32).ravel()); me.materials.append(BODY); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update()
    o = obj("man", me); o.location = (0, 0, .16); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; return o, P + np.array([0, 0, .16])
MAN, MP = man(); print("man", MP.min(0), MP.max(0))
# --- the monolith: Voronoi shards of a rough block, displaced by one continuous noise field so the uncracked block is seamless
BX = np.array([.56, .42, 1.21]); ZC = 1.21                                             # half sizes, centre
def rough(v):
    p = Vector(v); q = np.clip(np.abs(np.array(v) - [0, 0, ZC]) / BX, 0, 1).max(); k = max(0, (q - .55) / .45); taper = 1 - .10 * (v[2] / 2.42) ** 2
    d = noise.noise_vector(p * 1.5) * .075 + noise.noise_vector(p * 5) * .026 + noise.noise_vector(p * 14) * .009; z = v[2] + d.z * k * (1 if v[2] > .1 else 0)
    return (v[0] * taper + d.x * k, v[1] * taper + d.y * k, max(z, -.02))
def shards(n=300):
    pts = np.array([0, 0, ZC]) + (rng.random((n * 3, 3)) * 2 - 1) * BX; q = np.abs((pts - [0, 0, ZC]) / BX).max(1); keep = [p for p, a in zip(pts, q) if a > .55][:n]; pts = np.array(keep); tr = cKDTree(pts); L = []
    core = np.array([0, 0, ZC]) + (rng.random((60, 3)) * 2 - 1) * BX * .5; allp = np.r_[pts, core]; tr = cKDTree(allp)
    for i, p in enumerate(allp):                                                          # interior cells too: one that reaches the surface left a hole over the core (V11 fix)
        if i == len(pts): st = rng.bit_generator.state
        _, nb = tr.query(p, 42); hs = []
        for j in nb[1:]: d = allp[j] - p; hs.append([*d, -(d @ (allp[j] + p) / 2)])
        for a in range(3):
            for s in (-1, 1): e = np.zeros(4); e[a] = s; e[3] = -s * ([0, 0, ZC][a] + s * BX[a]); hs.append(e)
        v = HalfspaceIntersection(np.array(hs), p).intersections; v = np.unique(v.round(6), axis=0)
        if i >= len(pts) and np.abs((v - [0, 0, ZC]) / BX).max() < .97: continue
        h = ConvexHull(v); ct = v.mean(0); bm = bmesh.new(); bv = [bm.verts.new(q - ct) for q in v]
        for s in h.simplices:
            try: bm.faces.new([bv[k] for k in s])
            except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
        for _ in range(5):
            es = [e for e in bm.edges if e.calc_length() > .050]
            if not es: break
            bmesh.ops.subdivide_edges(bm, edges=es, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        rest = []
        for q in bm.verts: wv = np.array(q.co) + ct; r2 = rough(wv); q.co = Vector(r2) - Vector(ct); rest += r2
        me = bpy.data.meshes.new(f"s{i}"); bm.to_mesh(me); bm.free(); at = me.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.array(rest, np.float32)); me.materials.append(ROCK); me.update(); o = obj(f"s{i}", me); o.location = ct
        out_ = ct - np.array([0, 0, 1.15]); out_[2] *= .45; out_ /= np.linalg.norm(out_) + 1e-6; sp = 1.1 + 1.5 * rng.random() + .5 * (ct[2] / 2.4)
        L.append(dict(o=o, c=ct, v=out_ * sp + np.array([0, 0, .55 + .9 * rng.random()]) + rng.normal(0, .18, 3), ax=Vector(rng.normal(0, 1, 3)).normalized(), w=rng.uniform(1.2, 5), r=np.linalg.norm(v - ct, axis=1).max() * .45, d=np.linalg.norm(ct - np.array([0, -.2, 2.42])) + rng.uniform(-.12, .12), j=rng.random(), x=i >= len(pts)))
    rng.bit_generator.state = st; return L
SH = shards(); print("shards", len(SH), sum(len(q["o"].data.polygons) for q in SH))
bpy.ops.mesh.primitive_cube_add(size=1); COREO = bpy.context.object; COREO.scale = (BX[0] * 1.60, BX[1] * 1.60, 2.32); COREO.location = (0, 0, 1.18); COREO.data.materials.append(CORE)
bpy.ops.mesh.primitive_cylinder_add(radius=.52, depth=.16, location=(0, 0, .08), vertices=64); PED = bpy.context.object; PED.data.materials.append(ROCK); at = PED.data.attributes.new("rest", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", np.array([v.co for v in PED.data.vertices], np.float32).ravel())
# --- drops of gold
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1); DM = bpy.context.object.data; bpy.ops.object.shade_smooth(); DM.materials.append(GOLD); D0 = bpy.context.object
SPL = [obj(f"sp{k}", DM) for k in range(46)]; TOP = rough((0, -.20, 2.42))[2] - .004; IMP = Vector((0, -.20, TOP)); SPV = [(rng.uniform(0, 6.283), rng.uniform(.25, .75), rng.uniform(.5, 1.3), rng.uniform(.004, .013)) for _ in SPL]; POOL = obj("pool", DM)
def light(n, kind, loc, tgt, e, col, size=1, sy=None):
    l = bpy.data.lights.new(n, kind); l.energy = e; l.color = col
    if kind == "AREA": l.shape = "RECTANGLE"; l.size = size; l.size_y = sy or size
    else: l.shadow_soft_size = size
    o = obj(n, l); o.location = loc; aim(o, tgt); return o
def aim(o, tgt): o.rotation_euler = (Vector(tgt) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler()
KEY = light("key", "AREA", (-3.2, 1.8, 4.2), (0, 0, 1.4), 170, (.62, .76, 1), .8, 3.2); RIM = light("rim", "AREA", (2.8, 2.6, 2.6), (0, 0, 1.3), 210, (.70, .82, 1), .5, 3.4); FILL = light("fill", "AREA", (.6, -5, 3.4), (0, 0, 1.2), 14, (.7, .8, 1), 3)
DL = light("drop", "POINT", (0, 0, 3), (0, 0, 0), 0, (1, .50, .14), .04); IN = light("in", "POINT", (0, -.75, 1.6), (0, 0, 1), 0, (1, .48, .12), .3)
cam = bpy.data.cameras.new("c"); CAM = obj("cam", cam); sc.camera = CAM; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.dof.use_dof = True
LL = bpy.data.collections.new("no_floor"); [LL.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and not any(m and m.name == "floor" for m in o.data.materials)]
for o in (KEY, RIM): o.light_linking.receiver_collection = LL                          # V11 fix: the soft boxes no longer mirror in the floor
# drop schedule per frame: list of impact frames (drop released 'fall' frames before)
IMPS = [38, 96] + [int(q) for q in (124, 134, 143, 151, 158, 164, 169, 174, 178, 182, 186, 190, 194, 198, 202)] + [222] + [264, 272, 280, 287, 294, 300, 306, 311, 316, 321, 326] + [350] + [470]
def drop(f, slow):                                                                     # (z above the impact point, age since last impact in s)
    nx = min((i for i in IMPS if i > f), default=None); pv = max((i for i in IMPS if i <= f), default=None); g = 9.8 * slow * slow; z = None
    if nx: tt = (nx - f) / FPS; z = .5 * g * (.62 ** 2 - max(0, .62 - tt) ** 2) if False else (tt * 1.9 * slow ** .5 + .5 * g * tt * 0)
    return z, (f - pv) / FPS if pv is not None else None
def put(f):
    s = max(i for i in range(7) if f >= CUT[i]); u = (f - CUT[s]) / (CUT[s + 1] - CUT[s]); q = S(0, 1, u); T = f / FPS
    # cracks: front radius grows with the drops; gap = how far a shard shrinks away from its neighbours
    fr = 0 if f < 222 else (.22 + .62 * S(222, 250, f) if f < 258 else mix(.8, 3.1, S(262, 326, f))); br = max(0, f - 350) / FPS; glow = (0 if f < 222 else 26 * S(222, 230, f) - 4 * S(262, 326, f)) * (1 if f < 330 else mix(1, .35, S(330, 344, f)))
    tw = .34 * br + .10 * (1 - math.exp(-9 * br)); tw = tw + max(0, br - 1.6) ** 2 * .10                    # slow motion that starts with a kick
    for k in SH:
        o = k["o"]; op = S(k["d"] - .10, k["d"] + .22, fr) if fr > 0 else 0; sc_ = 1 - .034 * op * (.55 + .9 * k["j"]); o.scale = (sc_,) * 3; pu = .010 * op * k["j"]; p = k["c"] + (k["c"] - [0, 0, 1.2]) * pu * 1.2
        if br > 0:
            z = k["c"][2] + k["v"][2] * tw - 4.9 * tw * tw; land = (k["v"][2] + math.sqrt(k["v"][2] ** 2 + 19.6 * max(k["c"][2] - k["r"], .001))) / 9.8; tl = min(tw, land); p = k["c"] + np.array([k["v"][0] * tl, k["v"][1] * tl, 0]); p[2] = max(z, k["r"]) if tw < land else k["r"] * .8; o.rotation_mode = "AXIS_ANGLE"; o.rotation_axis_angle = (k["w"] * tl, *k["ax"])
        o.location = p
    for k in SH: k["o"].hide_render = k["x"] and f >= 350
    COREO.hide_render = f < 222 or f >= 350; mu.inputs[1].default_value = glow; mr.inputs[1].default_value = max(fr - .25, 0); mr.inputs[2].default_value = fr + .15
    MAN.hide_render = PED.hide_render = f < 350; em.inputs[1].default_value = 5.5 * (1 - S(0, 2.2, br)) + 1.5
    # drop + splash + pool
    slow = 1 if s in (0, 3) else .9; z, age = drop(f, slow); macro = s in (0, 3); rad = .036 if macro else .040; D0.hide_render = z is None or z > 3.2 or (s == 5 and f < 332); wob = math.sin(T * 26) * .10
    if z is not None: D0.location = IMP + Vector((0, 0, (.42 * (1 - max(0, 1 - z / 3.01) ** 2.2) if s == 0 else z * (.55 if macro else 1.55)) + rad)); D0.scale = (rad * (1 - wob * .5), rad * (1 - wob * .5), rad * (1.12 + wob))
    dl = 0
    for o, (a, vr, vz, rs) in zip(SPL, SPV):
        ok = age is not None and age < .75 and f < 350; ts = (age or 0) * .62; o.hide_render = not ok
        if ok: zz = vz * ts - 4.9 * ts * ts; o.hide_render = zz < -.02; o.location = IMP + Vector((math.cos(a) * vr * ts, math.sin(a) * vr * ts, max(zz, 0) + .004)); o.scale = (rs * (1 - .5 * ts),) * 3
    ok = age is not None and f < 350; POOL.hide_render = not ok or age > 1.6
    if ok: rr_ = .075 * (1 - math.exp(-7 * age)) * (1 - S(.7, 1.6, age)); POOL.location = IMP + Vector((0, 0, -.004)); POOL.scale = (rr_ + .001, rr_ * .9 + .001, .007 * (1 - S(.1, 1.5, age)) + .001); dl = 26 * math.exp(-5 * age)
    DL.data.energy = (3.2 if macro else 6) * (0 if D0.hide_render else 1) + dl * (.35 if macro else 1.5); DL.location = IMP + Vector((0, -.16, .12)) if dl > 2 else D0.location + Vector((0, -.09, .02)); IN.data.energy = 0
    # light: the days pass (shot 3) as a sweeping sun
    K, R_, FI = 170, 210, 14; KEY.location = (-3.2, 1.8, 4.2); RIM.location = (2.8, 2.6, 2.6)
    if s == 2: a = -2.6 + 2 * math.pi * 5 * u ** 1.7; KEY.location = (3.6 * math.cos(a), 3.2 * math.sin(a), 2.2 + 2.4 * abs(math.sin(a * .5))); K, R_, FI = 520, 190, 60
    if s == 1: KEY.location = (-4.6, -2.6, 3.6); K, R_, FI = 760, 150, 8; RIM.location = (4.4, .6, 3.0)
    if s in (0, 3): KEY.location = (-2.6, -1.6, 4.0); K, R_, FI = 110, 150, 6
    if s == 4: KEY.location = (-3.0, -2.6, 3.4); K, R_, FI = 150, 130, 5
    if s == 5: KEY.location = (-3.0, -2.6, 3.4); K, R_, FI = 60, 70, 2
    if s == 6: e = math.exp(-br * 2.6); K, R_, FI = mix(520, 60, e), mix(460, 140, e), 9 + 14 * S(.8, 3, br); KEY.location = (-3.4, .9, 3.4); IN.location = (0, -1.1, 1.5); IN.data.energy = 420 * e + 12
    for o, e in ((KEY, K), (RIM, R_), (FILL, FI)): o.data.energy = e
    aim(KEY, (0, 0, 1.4))
    # camera
    if s == 0: zz = D0.location.z if f < 38 else TOP + .036; g0 = S(24, 46, f); p, t_, L, fs = (mix(.10, .30, q), mix(-.62, -1.05, g0), mix(zz + .02, TOP + .20, g0)), (0, -.20, mix(zz + .035, TOP - .02, g0)), 50, 3.2
    elif s == 1: p, t_, L, fs = (mix(-.9, -.2, q), mix(-6.6, -5.6, q), mix(.45, .65, q)), (0, 0, 1.74), 35, 5.6
    elif s == 2: a = -1.57 + mix(-.95, .75, u); p, t_, L, fs = (5.0 * math.cos(a), 5.0 * math.sin(a), mix(1.1, 2.3, q)), (0, 0, 1.50), 38, 5.6
    elif s == 3: p, t_, L, fs = (mix(-.55, -.28, q), mix(-1.45, -1.05, q), TOP + mix(.24, .12, q)), (0, -.30, TOP - mix(.02, .12, q)), 50, 2.4
    elif s == 4: a = -1.57 + mix(.62, -.18, q); d = mix(2.3, 4.4, q); p, t_, L, fs = (d * math.cos(a), d * math.sin(a), mix(1.9, 1.25, q)), (0, 0, mix(1.75, 1.30, q)), 35, 4
    elif s == 5: p, t_, L, fs = (0, -4.55, 1.15), (0, 0, mix(1.55, 1.50, q)), 35, 4
    else: a = -1.57 + mix(0, .42, S(0, 1, u)); d = mix(4.4, 1.95, S(.12, 1, u)); p, t_, L, fs = (d * math.cos(a), d * math.sin(a), mix(1.15, 1.22, S(0, .9, u))), (0, 0, mix(1.35, 1.66, q)), 35, 4
    sh = 0 if s != 6 else .035 * math.exp(-br * 5); CAM.location = Vector(p) + Vector((sh * math.sin(f * 2.3), 0, sh * math.cos(f * 3.1))); aim(CAM, t_); cam.lens = L; foc = IMP if macro else Vector((0, -.35, 1.4)); cam.dof.focus_distance = max(.2, (Vector(CAM.location) - Vector(foc)).length); cam.dof.aperture_fstop = fs
    nf.inputs["W"].default_value = T * .25
for f in range(F0, F1 + 1, STEP):
    p = out / f"{f:04d}.png"
    if p.exists(): continue
    p.touch(); put(f); r.filepath = str(p); bpy.ops.render.render(write_still=True); print("f", f, flush=True)
