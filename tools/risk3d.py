"""V7 pilot D "NO RISK. NO REWARD." — original 3D animation (Blender/Cycles, CPU). No stock, no templates.
python risk3d.py <out_dir> <first> <last> [step] [scale%] [spp]      30 fps, frames 0..389 (13.0 s, 120-BPM grid = 15 f/beat)
Story: gold sphere hops over floating obsidian slabs (N-O-R-I-S-K lights up per beat, each slab falls behind it) → leap into the
void → dive → impact → 25k pins rise and gild into the full phrase; the final full stop IS the sphere (loops to frame 0)."""
import math, random, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
F0, F1 = int(sys.argv[2]), int(sys.argv[3]); STEP = int(sys.argv[4]) if len(sys.argv) > 4 else 1
SC = int(sys.argv[5]) if len(sys.argv) > 5 else 100; SPP = int(sys.argv[6]) if len(sys.argv) > 6 else 32
FONTS = "/home/user/p02data/fonts/"
N = 390; HOP = 15; S2, S3, S4, END = 90, 129, 162, N       # leap, dive, impact
random.seed(7); rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; r = sc.render
r.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.glossy_bounces = 4; c.diffuse_bounces = 2
c.sample_clamp_indirect = 4; r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, SC, 30
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
_t = w.node_tree; _bg = _t.nodes["Background"]; _tc = _t.nodes.new("ShaderNodeTexCoord"); _sx = _t.nodes.new("ShaderNodeSeparateXYZ"); _mr = _t.nodes.new("ShaderNodeMapRange"); _cr = _t.nodes.new("ShaderNodeValToRGB")
_mr.inputs[1].default_value = -1; _t.links.new(_tc.outputs["Generated"], _sx.inputs[0]); _t.links.new(_sx.outputs[2], _mr.inputs[0]); _t.links.new(_mr.outputs[0], _cr.inputs[0]); _t.links.new(_cr.outputs[0], _bg.inputs[0])
_e = _cr.color_ramp.elements; _e[0].color = (0.13, 0.05, 0.015, 1); _e[1].color = (0.03, 0.05, 0.10, 1); _m = _e.new(0.42); _m.color = (0.02, 0.012, 0.010, 1); _m = _e.new(0.55); _m.color = (0.006, 0.010, 0.022, 1)
_bg.inputs[1].default_value = 0.8


def mat(n, base, metal=0, rough=0.3, coat=0, emit=None, es=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = es
    return m


GOLD = mat("gold", (1.0, 0.60, 0.20), 1, 0.14); OBS = mat("obs", (0.012, 0.013, 0.016), 0, 0.22, 1); DARK = mat("dark", (0.02, 0.02, 0.022), 0.6, 0.3)
EDGE = mat("edge", (0.02, 0.015, 0.01), 0.2, 0.3, 0, (1, 0.55, 0.2), 0.0)


def key(o, f, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)


def area(name, loc, target, size, power, col, sy=None):
    l = bpy.data.lights.new(name, "AREA"); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = "RECTANGLE"; l.size_y = sy
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def box(name, dims, m, bevel=0.0, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o


ease = lambda t: t * t * (3 - 2 * t)
clamp = lambda t: max(0.0, min(1.0, t))
# ---------- slabs with inlaid letters
GAP, R, OFF = 3.55, 0.46, -1.02
font = bpy.data.fonts.load(FONTS + "Anton-Regular.ttf")
slabs, letters = [], []
drift = [0, 0.55, -0.5, 0.35, -0.6, 0.1]
for i, ch in enumerate("NORISK"):
    z = -0.12 * i
    s = box(f"slab{i}", (2.6, 3.1, 0.62), OBS, 0.05, (drift[i], i * GAP, z - 0.31)); slabs.append(s)
    cu = bpy.data.curves.new(ch, "FONT"); cu.body = ch; cu.font = font; cu.size = 2.15; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.012; cu.bevel_depth = 0.008
    t = bpy.data.objects.new("L" + ch, cu); sc.collection.objects.link(t); t.parent = s; t.location = (0, 0.36, 0.315)
    m = mat("lm" + ch, (0.55, 0.32, 0.1), 1, 0.25, 0, (1.0, 0.50, 0.14), 0.0); cu.materials.append(m); letters.append(m)
    e = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    land = i * HOP
    for f, v in ((land - 2, 0.12), (land + 1, 7.0), (land + 9, 3.2), (land + 34, 2.0)): e.default_value = v; e.keyframe_insert("default_value", frame=f)
    x0, y0, z0 = s.location
    for f in range(-1, S2 + 45):
        a = f - land
        bob = 0.05 * math.sin(f * 0.09 + i * 1.7)
        dz = -0.20 * math.exp(-a / 5) * math.sin(min(a, 14) / 14 * math.pi) if 0 <= a else 0
        fall = max(0, a - 13) / 30
        rx, ry = (0.5 * fall ** 1.5 * (1 if i % 2 else -1), 0.7 * fall ** 1.6 * (-1 if i % 3 else 1))
        key(s, f, (x0, y0, z0 + bob + dz - 4.9 * fall ** 2 * 1.6), (rx, ry, 0.15 * fall))
# ---------- the sphere
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R); ball = bpy.context.object; bpy.ops.object.shade_smooth(); ball.data.materials.append(GOLD)
bpy.ops.mesh.primitive_torus_add(major_radius=R * 0.995, minor_radius=0.018, major_segments=96, minor_segments=12, rotation=(0, math.pi / 2, 0)); ring = bpy.context.object
ring.data.materials.append(DARK); bpy.ops.object.shade_smooth(); ring.parent = ball
top = lambda i: -0.12 * i + R + 0.01
LAUNCH = Vector((drift[5], 5 * GAP + OFF, top(5)))
FX, FY, FZ = 0.0, 5 * GAP + 13.0, -60.0           # centre of the pin field (its top plane)
CELL = 0.085; NX, NY = 210, 300; TX, TY = 45, 43     # text block (120x214 cells) centred in a wider field
# text mask on the pin grid (4 lines); full stop of the last line = the sphere's landing point
S = 8; im = Image.new("L", (120 * S, 214 * S)); d = ImageDraw.Draw(im); y = 22
for line, wd in (("NO", 46), ("RISK.", 92), ("NO", 46), ("REWARD", 86)):
    fs = 10
    while True:
        f = ImageFont.truetype(FONTS + "Anton-Regular.ttf", fs); b = d.textbbox((0, 0), line, font=f)
        if b[2] - b[0] >= wd * S or b[3] - b[1] > 46 * S: break
        fs += 4
    d.text((13 * S - b[0], y * S - b[1]), line, font=f, fill=255); bx = (13 * S + b[2] - b[0], y * S + b[3] - b[1]); y += (b[3] - b[1]) / S + 8
STOP = (bx[0] / S + 6.6, bx[1] / S - 5.4)
mask = np.zeros((NY, NX), np.float32); mask[TY:TY + 214, TX:TX + 120] = np.asarray(im.resize((120, 214), Image.LANCZOS)).astype(np.float32) / 255; STOP = (STOP[0] + TX, STOP[1] + TY); mask = np.clip((mask - 0.35) / 0.3, 0, 1)
gx = (np.arange(NX) - NX / 2 + 0.5) * CELL + FX; gy = (NY / 2 - np.arange(NY) - 0.5) * CELL + FY
GX, GY = np.meshgrid(gx, gy); BX = (STOP[0] - NX / 2) * CELL + FX; BY = (NY / 2 - STOP[1]) * CELL + FY
DIST = np.hypot(GX - BX, GY - BY); JIT = rng.random(GX.shape).astype(np.float32)


def ballpos(f):
    if f < S2:                                    # hops: land on slab i at frame 15 i (frame 0 = already landing on N)
        i = min(4, int(f // HOP)); u = (f - i * HOP) / HOP
        if f >= 5 * HOP: return Vector((drift[5], 5 * GAP + OFF, top(5) - 0.10 * math.sin(math.pi * (f - 75) / 15)))
        a, b = Vector((drift[i], i * GAP + OFF, top(i))), Vector((drift[i + 1], (i + 1) * GAP + OFF, top(i + 1)))
        p = a.lerp(b, u); p.z += 1.55 * 4 * u * (1 - u); return p
    if f < S3:                                    # the leap (time stretched)
        u = (f - S2) / (S3 - S2); p = LAUNCH.lerp(Vector((BX, BY, 2.4)), 0.72 * u); p.z = LAUNCH.z + 3.6 * math.sin(u * math.pi * 0.62); return p
    if f < S4:
        a = LAUNCH.lerp(Vector((BX, BY, 2.4)), 0.72); a.z = LAUNCH.z + 3.6 * math.sin(math.pi * 0.62)
        u = (f - S3) / (S4 - S3); q = ease(min(1, u * 1.4)); return Vector((a.x + (BX - a.x) * q, a.y + (BY - a.y) * q, a.z + (FZ + R - a.z) * u ** 1.8))
    a = f - S4                                    # impact, small damped bounces, then rests as the full stop
    z = FZ + R - 0.35 * math.exp(-a / 14) * math.cos(a / 5) + 0.55 * ease(clamp((a - 45) / 50))
    return Vector((BX, BY, z))


for f in range(-1, N + 1):
    p = ballpos(max(0, f)); roll = f * 0.17 if f < S4 else S4 * 0.17 + 2 * (1 - math.exp(-(f - S4) / 20))
    key(ball, f, p, (-roll, 0.12, 0.25))
# K slab breaks when the sphere leaves
for k in range(44):
    s = random.uniform(0.12, 0.5); o = box(f"deb{k}", (s, s * random.uniform(.5, 1), s * random.uniform(.4, .9)), OBS, 0.015)
    p0 = Vector((drift[5] + random.uniform(-1.1, 1.1), 5 * GAP + random.uniform(-1.4, 1.4), -0.9)); v = Vector((random.uniform(-1.6, 1.6), random.uniform(-1, 2.2), random.uniform(1.2, 4.2))); av = [random.uniform(-3, 3) for _ in range(3)]
    for f in range(S2 - 2, S3 + 34, 2):
        t = max(0, f - S2) / 30 * 0.8; key(o, f, p0 + v * t + Vector((0, 0, -3.2 * t * t)) + (Vector((0, 0, -3)) if f < S2 else Vector()), [a * t for a in av])
# ---------- the abyss: tall columns with hairline lights
for k in range(70):
    side = random.choice((-1, 1)); x = side * random.uniform(6.0, 20); yy = random.uniform(-6, 48); wd = random.uniform(.8, 2.4)
    box(f"col{k}", (wd, wd, 80), DARK, 0.03, (x, yy, -38 + random.uniform(-6, 9)))
    if k % 2 == 0:
        col = (1, .55, .2) if k % 3 else (.35, .6, 1)
        box(f"ln{k}", (0.03, 0.03, random.uniform(8, 30)), mat(f"ln{k}", (0, 0, 0), 0, .5, 0, col, random.uniform(5, 14)), 0, (x - side * (wd / 2 + .03), yy - wd / 2 - .02, random.uniform(-55, 2)))
ABYSS = []
for k in range(16):                               # light gates passed in the dive
    z = -6 - k * 3.4
    for sx in (-1, 1): ABYSS.append(box(f"g{k}{sx}", (0.05, 5.5, 0.05), mat(f"g{k}{sx}", (0, 0, 0), 0, .5, 0, (1, .52, .18), 10), 0, (BX + sx * 3.2, BY, z)))
# ---------- pins (one mesh, updated per frame)
n = NX * NY; h = CELL * 0.485
cube = np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], np.float32)
V = np.zeros((n, 8, 3), np.float32); V[:, :, 0] = GX.reshape(-1, 1) + cube[:, 0] * h; V[:, :, 1] = GY.reshape(-1, 1) + cube[:, 1] * h; V[:, :4, 2] = FZ - 2.0
quads = np.array([(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); faces = (np.arange(n)[:, None, None] * 8 + quads).reshape(-1, 4)
me = bpy.data.meshes.new("pins"); me.vertices.add(n * 8); me.loops.add(faces.size); me.polygons.add(len(faces))
me.vertices.foreach_set("co", V.ravel()); me.loops.foreach_set("vertex_index", faces.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4))
me.update(); at = me.attributes.new("g", "FLOAT", "POINT"); pins = bpy.data.objects.new("pins", me); sc.collection.objects.link(pins)
pm = mat("pin", (0.02, 0.021, 0.025), 0.35, 0.3); nt = pm.node_tree; b = nt.nodes["Principled BSDF"]; a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "g"
for inp, lo, hi in (("Base Color", (0.014, 0.015, 0.018, 1), (1.0, 0.58, 0.19, 1)), ("Emission Color", (0, 0, 0, 1), (1, .45, .1, 1))):
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = lo; mx.inputs[7].default_value = hi; nt.links.new(a.outputs["Fac"], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs[inp])
cl = nt.nodes.new("ShaderNodeClamp"); nt.links.new(a.outputs["Fac"], cl.inputs[0]); nt.links.new(cl.outputs[0], b.inputs["Metallic"])
mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; mm.inputs[1].default_value = 6; mm.inputs[2].default_value = -6; mm.use_clamp = False; nt.links.new(a.outputs["Fac"], mm.inputs[0])
m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MAXIMUM"; m2.inputs[1].default_value = 0; nt.links.new(mm.outputs[0], m2.inputs[0]); nt.links.new(m2.outputs[0], b.inputs["Emission Strength"])
me.materials.append(pm)


def set_pins(f):
    a = f - S4; z = 0.10 * JIT * (1 - 0.72 * mask) + 0.04 * np.sin(GX * 1.3 + f * .05) * np.cos(GY * 1.1 - f * .04); g = np.zeros_like(z)
    if a >= 0:
        front = a * 0.30                          # shock wave travelling through the field
        ringw = np.exp(-((DIST - front) / 0.55) ** 2) * math.exp(-a / 45); z = z + 1.15 * ringw - 0.6 * np.exp(-(DIST / .5) ** 2) * math.exp(-a / 20)
        up = np.clip((a - 26 - DIST * 3.0 - JIT * 9) / 24, 0, 1); up = 1 - (1 - up) ** 3
        z = z + mask * up * 0.95; g = np.clip(mask * np.clip(up * 1.6, 0, 1), 0, 1) + 1.0 * ringw ** 2 * 1.35
    V[:, 4:, 2] = FZ - 0.12 + z.reshape(-1, 1); me.vertices.foreach_set("co", V.ravel())
    at.data.foreach_set("value", np.repeat(g.astype(np.float32).ravel(), 8)); me.update()


# ---------- light + camera
rim = area("rim", (-4, 10, 5), (0, 2, 0), 5, 1500, (1, .72, .45)); fill = area("fill", (5, -4, 6), (0, 1, 0), 6, 520, (.55, .72, 1)); strip = area("strip", (0, 3, 7), (0, 3, 0), .6, 420, (1, .9, .75), 9)
LO = [(o, Vector(o.location)) for o in (rim, fill, strip)]
k1 = area("k1", (FX - 9, FY + 7, FZ + 6), (FX, FY, FZ), 4, 2600, (1, .74, .46), 9); k2 = area("k2", (FX + 10, FY - 3, FZ + 7), (FX, FY, FZ), 6, 900, (.5, .7, 1)); k3 = area("k3", (FX, FY + 14, FZ + 5), (FX, FY, FZ), 12, 1600, (1, .82, .6), 2); k4 = area("k4", (FX - 3, FY - 9, FZ + 9), (FX, FY - 4, FZ), 5, 1100, (1, .8, .55))
imp = bpy.data.lights.new("imp", "POINT"); imp.color = (1, .6, .25); imp.shadow_soft_size = .3; io = bpy.data.objects.new("imp", imp); sc.collection.objects.link(io); io.location = (BX, BY, FZ + 1.6)
for f, e in ((S4 - 1, 0), (S4, 5000), (S4 + 4, 2500), (S4 + 26, 60)): imp.energy = e; imp.keyframe_insert("energy", frame=f)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.dof.use_dof = True; cam.data.dof.focus_object = ball; cam.data.dof.aperture_fstop = 1.1; cam.data.clip_end = 300


def camera(f):
    """returns position, look-at, lens, up"""
    p = ballpos(f)
    if f < S2:
        u = ease(clamp(f / 34)); i = f / HOP; bx = p.x * .35; yb = i * GAP if f < 75 else 5 * GAP
        yb = min(yb, 5 * GAP)
        A, Al = Vector((.95, OFF - 1.95, .62)), Vector((-.02, OFF + .5, .60)); B = Vector((bx + 1.5 * math.sin(f * .035), yb - 4.3, 6.4 - 1.5 * clamp((f - 60) / 30))); Bl = Vector((bx, yb + 1.0, -.2))
        sh = .05 * math.exp(-(f % 15) / 3) if f < 80 else 0
        return A.lerp(B, u) + Vector((0, 0, -sh)), Al.lerp(Bl, u), 26 + 4 * u
    if f < S3:
        u = (f - S2) / (S3 - S2); an = -2.35 + 1.75 * ease(u); rad = 3.0 - .6 * math.sin(math.pi * u)
        return p + Vector((rad * math.sin(an), rad * math.cos(an) * -1 if False else rad * math.cos(an), -.9 + 1.9 * u)), p + Vector((0, 0, -.1)), 30
    if f < S4:
        u = (f - S3) / (S4 - S3); return p + Vector((.35 * math.sin(u * 5), -.9 - .2 * u, 3.1 + 1.2 * math.sin(math.pi * u))), p + Vector((0, .15, -6)), 20
    a = f - S4; u = ease(clamp((a - 8) / 86)); sh = .16 * math.exp(-a / 5) * math.sin(a * 2.4)
    A, Al = Vector((BX - 1.6, BY - 3.6, FZ + 1.15 + sh)), Vector((BX - .7, BY + 1.6, FZ + .35)); hold = clamp((a - 94) / 100)
    B = Vector((FX + .85 - .7 * hold, FY - 6.5 + 1.2 * hold, FZ + 19.4 - 1.0 * hold)); Bl = Vector((FX + .85 - .7 * hold, FY - 1.6, FZ + .2)); mid = Vector((BX - 4.5, BY - 3.5, FZ + 6))
    P = A * (1 - u) ** 2 + mid * 2 * u * (1 - u) + B * u * u; L = Al.lerp(Bl, u); lens = 24 + 8 * u
    z = clamp((f - 362) / (N - 362))              # plunge into the full stop → match cut to frame 0
    if z: q = z ** 2.6; c0 = Vector((BX, BY, ballpos(f).z)); P = P.lerp(c0 + Vector((.95, -1.95, .16)), q); L = L.lerp(c0 + Vector((-.02, .5, .14)), min(1, q * 1.3)); lens += (26 - lens) * q
    return P, L, lens


for f in range(-1, N + 1):
    P, L, ln = camera(max(0, min(N - 1, f))); q = (L - P).to_track_quat("-Z", "Y"); cam.rotation_mode = "QUATERNION"
    if S3 <= f < S4: q = (L - P).to_track_quat("-Z", "Y")
    cam.location = P; cam.rotation_quaternion = q; cam.data.lens = ln
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam.data.keyframe_insert("lens", frame=f)
cuts = (S2, S3, S4)
for f in range(F0, F1 + 1, STEP):
    p = out / f"f{f:04d}.png"
    if p.exists(): continue
    sc.frame_set(f); r.use_motion_blur = f not in cuts and f + 1 not in cuts
    b0 = ballpos(f)
    for o, l in LO: o.location = l + (Vector((0, b0.y, 0)) if f < S2 else b0 + Vector((0, -2, 0)) if f < S4 else Vector((0, 0, 500)))
    low = f >= S4 - 12; pins.hide_render = not (f >= S3)
    for o in (k1, k2, k3, k4): o.hide_render = not (f >= S3)
    cam.data.dof.aperture_fstop = .9 if f < 30 else 2.2 if f < S2 else 1.2 if f < S3 else 4 if f < S4 else 2.0 + 8 * clamp((f - S4) / 60)
    for o in bpy.data.objects:
        if o.name.startswith(("g", "ln", "col")) and o.type == "MESH": o.hide_render = f >= S4 and not (o.name.startswith("ln") and abs(o.location.x - FX) > 11)
    if f >= S3: set_pins(f)
    r.filepath = str(p); bpy.ops.render.render(write_still=True)
