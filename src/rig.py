"""Shared helpers. 1 unit = 100 px on the plane y=0. The bar is centred on the world origin."""
import bpy, math, random
import numpy as np
from mathutils import Vector, noise as mnoise

HW, HH = 0.07, 0.74
CX, CZ = -1.60, 0.0          # world point in the middle of the picture (bar centre is at px 700, 675)
WARM = (1.0, 0.56, 0.22)
COOL = (0.30, 0.62, 1.0)
C = bpy.context

def reset(samples=64, scale=100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = C.scene
    s.render.engine = 'CYCLES'
    p = C.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = (d.type == 'METAL')
    s.cycles.device = 'GPU'
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    try: s.cycles.denoising_use_gpu = True
    except Exception: pass
    s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 24
    s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 4; s.cycles.transmission_bounces = 6
    s.cycles.sample_clamp_indirect = 3.0
    s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1350, scale
    s.render.image_settings.file_format = 'OPEN_EXR'
    s.render.image_settings.color_depth = '16'
    s.render.image_settings.exr_codec = 'DWAB'
    s.render.image_settings.color_mode = 'RGB'
    s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    ambient((0.006, 0.014, 0.022), 1.0)
    return s

def ambient(col, k):
    b = C.scene.world.node_tree.nodes.get("Background")
    if b is None:
        nt = C.scene.world.node_tree; b = nt.nodes.new("ShaderNodeBackground"); b.name = "Background"
        o = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(b.outputs[0], o.inputs[0])
    b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k

def sky(low, high, H=.35):
    """soft gradient behind everything: low at the horizon, high above"""
    nt = C.scene.world.node_tree; n = nt.nodes; l = nt.links; b = n["Background"]; b.inputs[1].default_value = 1
    tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0]); r = n.new("ShaderNodeValToRGB"); mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = H
    l.new(sp.outputs[2], mr.inputs[0]); l.new(mr.outputs[0], r.inputs[0]); r.color_ramp.interpolation = 'EASE'; r.color_ramp.elements[0].color = (*low, 1); r.color_ramp.elements[1].color = (*high, 1); l.new(r.outputs[0], b.inputs[0])

class Cam:
    def __init__(s, D=16, x=None, h=0.0, blur=0.35, clip=6000):
        s.D = D; c = bpy.data.cameras.new("c"); s.o = bpy.data.objects.new("c", c)
        C.scene.collection.objects.link(s.o); C.scene.camera = s.o
        c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; s.lens = 36 * D / 10.8; c.lens = s.lens
        c.clip_start = 0.05; c.clip_end = clip
        s.o.rotation_euler = (math.pi / 2, 0, 0)
        c.dof.use_dof = blur > 0; s.blur = blur
        s.at(CX if x is None else x, h)
    def at(s, x, h, D=None):
        """move the camera, the plane y=0 and so the bar stay where they are in the picture"""
        D = D or s.D; c = s.o.data
        k = D / s.D                     # width of the picture at y=0 grows with distance
        s.o.location = (x, -D, h)
        c.shift_x = (CX * k - x) / (10.8 * k) if True else 0
        c.shift_y = (CZ - h) / (10.8 * k)
        c.dof.focus_distance = D
        c.dof.aperture_fstop = max(1e-4, s.lens * 1e-3 / max(s.blur, 1e-3))

# ---------- materials
def _nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); return m, nt, o

def mat(col, rough=0.6, metal=0.0, spec=0.5, bump=0.0, bscale=8.0, stretch=(1, 1, 1), var=0.0, emit=None, es=0.0, sss=0.0, coat=0.0, detail=6, sheen=0.0):
    m, nt, o = _nt("m"); n = nt.nodes; l = nt.links
    p = n.new("ShaderNodeBsdfPrincipled"); l.new(p.outputs[0], o.inputs[0])
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal; p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat; p.inputs["Sheen Weight"].default_value = sheen
    if sss: p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Scale"].default_value = 0.4; p.inputs["Subsurface Radius"].default_value = (1, .45, .2)
    if emit: p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = es
    if bump or var:
        tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
        l.new(tc.outputs["Object"], mp.inputs[0])
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = bscale; t.inputs["Detail"].default_value = detail
        l.new(mp.outputs[0], t.inputs["Vector"])
        if bump:
            b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = min(1, bump); b.inputs["Distance"].default_value = 0.05 * max(1, bump)
            l.new(t.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
        if var:
            r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
            r.color_ramp.elements[0].color = (*[c * (1 - var) for c in col], 1); r.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in col], 1)
            l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs["Base Color"])
    m["p"] = p.name
    return m

def emis(col=WARM, k=6.0, sample=True):
    m, nt, o = _nt("e"); e = nt.nodes.new("ShaderNodeEmission"); e.name = "E"
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k
    nt.links.new(e.outputs[0], o.inputs[0])
    if not sample: m.cycles.emission_sampling = 'NONE'
    return m

def setk(m, k): m.node_tree.nodes["E"].inputs[1].default_value = k

def glass(tint=(1, 1, 1), rough=0.02, ior=1.45, extra=0.0):
    """clear shell without noise: see through plus fresnel reflection"""
    m, nt, o = _nt("g"); n = nt.nodes; l = nt.links
    t = n.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (*tint, 1)
    g = n.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = rough
    f = n.new("ShaderNodeFresnel"); f.inputs[0].default_value = ior
    a = n.new("ShaderNodeMath"); a.operation = 'ADD'; a.inputs[1].default_value = extra; a.use_clamp = True
    x = n.new("ShaderNodeMixShader"); l.new(f.outputs[0], a.inputs[0]); l.new(a.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2])
    l.new(x.outputs[0], o.inputs[0]); return m

def flame_mat(k=9.0):
    """soft edge, hot in the middle, bluish at the foot"""
    m, nt, o = _nt("f"); n = nt.nodes; l = nt.links
    e = n.new("ShaderNodeEmission"); e.name = "E"; e.inputs[1].default_value = k
    t = n.new("ShaderNodeBsdfTransparent"); x = n.new("ShaderNodeMixShader")
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35
    tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sp.inputs[0])
    mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -HH; mr.inputs[2].default_value = HH; l.new(sp.outputs[2], mr.inputs[0])
    r = n.new("ShaderNodeValToRGB"); cr = r.color_ramp
    cr.elements[0].position = 0; cr.elements[0].color = (.10, .16, .34, 1); cr.elements[1].position = 1; cr.elements[1].color = (1, .38, .08, 1)
    a = cr.elements.new(.13); a.color = (.95, .36, .10, 1); a = cr.elements.new(.38); a.color = (1, .62, .28, 1); a = cr.elements.new(.7); a.color = (1, .56, .20, 1)
    l.new(mr.outputs[0], r.inputs[0]); l.new(r.outputs[0], e.inputs[0])
    pw = n.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; l.new(lw.outputs["Facing"], pw.inputs[0])
    l.new(pw.outputs[0], x.inputs[0]); l.new(e.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; return m

# ---------- shapes
def link(name, verts, faces, m=None, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); o.location = loc; C.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o

_BF = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
def box(x0, x1, y0, y1, z0, z1, m=None, bevel=0.0):
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); a, b, d = (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2
    v = [(-a, -b, -d), (-a, b, -d), (a, b, -d), (a, -b, -d), (-a, -b, d), (-a, b, d), (a, b, d), (a, -b, d)]
    o = link("box", v, _BF, m, loc=c)
    if bevel:
        mo = o.modifiers.new("b", 'BEVEL'); mo.width = bevel; mo.segments = 3
        o.data.polygons.foreach_set("use_smooth", [True] * 6); mo.harden_normals = True
    return o

def lathe(prof, m=None, seg=64, loc=(0, 0, 0), smooth=True):
    """prof: list of (radius, z)"""
    v = []; f = []; n = len(prof)
    for r, z in prof:
        for i in range(seg): a = 2 * math.pi * i / seg; v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(n - 1):
        for i in range(seg): k = (i + 1) % seg; f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    if prof[0][0] > 1e-5: f.append(tuple(range(seg))[::-1])
    if prof[-1][0] > 1e-5: f.append(tuple(range((n - 1) * seg, n * seg)))
    return link("lathe", v, f, m, smooth, loc)

def cyl(r, z0, z1, m=None, loc=(0, 0, 0), seg=48, r2=None, b=0.0):
    r2 = r if r2 is None else r2
    p = [(r, z0), (r2, z1)] if not b else [(r - b, z0), (r, z0 + b), (r2, z1 - b), (r2 - b, z1)]
    o = lathe(p, m, seg, loc, smooth=False)
    ps = o.data.polygons
    for q in ps: q.use_smooth = len(q.vertices) == 4
    return o

def ball(r, loc, m=None, sc=(1, 1, 1), seg=48):
    p = [(max(1e-6, math.sin(math.pi * i / (seg // 2))) , -math.cos(math.pi * i / (seg // 2))) for i in range(seg // 2 + 1)]
    o = lathe([(a * r, b * r) for a, b in p], m, seg, loc); o.scale = sc; return o

def tube(pts, r, m=None, cyc=False):
    cu = bpy.data.curves.new("t", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = cyc; s.use_smooth = True
    o = bpy.data.objects.new("t", cu); C.scene.collection.objects.link(o)
    if m: cu.materials.append(m)
    return o

def grid(fn, us, vs, m=None, smooth=True):
    """fn(u, v) gives arrays X, Y, Z"""
    U, V = np.meshgrid(us, vs); X, Y, Z = fn(U, V)
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); a, b = len(us), len(vs)
    f = [(j * a + i, j * a + i + 1, (j + 1) * a + i + 1, (j + 1) * a + i) for j in range(b - 1) for i in range(a - 1)]
    return link("grid", P, f, m, smooth)

def quads(cs, m):
    """many upright rectangles facing the camera: (x, y, z, half width, half height)"""
    v = []; f = []
    for i, (x, y, z, a, b) in enumerate(cs):
        v += [(x - a, y, z - b), (x + a, y, z - b), (x + a, y, z + b), (x - a, y, z + b)]; f.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
    return link("quads", v, f, m)

def bar(m=None, y=0.0, k=6.0):
    m = m or emis(WARM, k); return quads([(0, y, 0, HW, HH)], m), m

def _hash(ix, iy, s):
    n = (ix * 374761393 + iy * 668265263 + s * 1442695041) & 0x7fffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def vnoise(x, y, s=0):
    x = np.asarray(x, float); y = np.asarray(y, float); xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64)
    fx = x - xi; fy = y - yi; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    a, b, c, d = _hash(xi, yi, s), _hash(xi + 1, yi, s), _hash(xi, yi + 1, s), _hash(xi + 1, yi + 1, s)
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy
def fbm(x, y, s=0, o=5):
    r = 0; a = .5
    for i in range(o): r = r + a * vnoise(np.asarray(x) * 2 ** i, np.asarray(y) * 2 ** i, s + i); a *= .5
    return r

# ---------- light
def point(loc, P, col=WARM, r=0.1):
    d = bpy.data.lights.new("p", 'POINT'); d.energy = P; d.color = col; d.shadow_soft_size = r
    o = bpy.data.objects.new("p", d); o.location = loc; o.visible_glossy = False; C.scene.collection.objects.link(o); return o
def area(loc, to, P, size, col=COOL, sy=None, gl=True):
    d = bpy.data.lights.new("a", 'AREA'); d.energy = P; d.color = col; d.size = size
    if sy: d.shape = 'RECTANGLE'; d.size_y = sy
    o = bpy.data.objects.new("a", d); o.location = loc; C.scene.collection.objects.link(o); aim(o, to); o.visible_camera = False; o.visible_glossy = gl; return o
def spot(loc, to, P, ang, col=WARM, r=.05, blend=.3):
    d = bpy.data.lights.new("s", 'SPOT'); d.energy = P; d.color = col; d.shadow_soft_size = r; d.spot_size = ang; d.spot_blend = blend
    o = bpy.data.objects.new("s", d); o.location = loc; C.scene.collection.objects.link(o); aim(o, to); return o
def sun(to, k, col=COOL, ang=.02):
    d = bpy.data.lights.new("sun", 'SUN'); d.energy = k; d.color = col; d.angle = ang
    o = bpy.data.objects.new("sun", d); C.scene.collection.objects.link(o); o.rotation_euler = Vector(to).to_track_quat('-Z', 'Y').to_euler(); return o
def aim(o, to): o.rotation_euler = (Vector(to) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()

def stars(y=3000, n=420, z0=0.0, z1=1.0, D=16, h=0.0, x=CX, k=2.0, seed=3):
    """small quads far away; positions are given as picture positions (z0..z1 in units on the plane y=0)"""
    rnd = random.Random(seed); s = (y + D) / D; a = []
    for i in range(n):
        px = rnd.uniform(-7.2, 4.0); pz = rnd.uniform(z0, z1); q = .0035 + .0085 * rnd.random() ** 4
        a.append((x + (px - x) * s, y, h + (pz - h) * s, q * s, q * s))
    return quads(a, emis((.75, .88, 1), k, False))

def flame(w=0.13, k=9.0, seg=40, down=False):
    prof = []
    for i in range(41):
        u = i / 40; r = w * math.sin(math.pi * min(1, u ** .62)) ** .85 if 0 < u < 1 else 0
        prof.append((max(r, 1e-6), (-HH + 2 * HH * u) * (-1 if down else 1)))
    m = flame_mat(k); o = lathe(prof, m, seg); o["w"] = w
    base = np.array([v.co for v in o.data.vertices])
    def lick(t, amp=1.0, lean=0.0):
        u = (base[:, 2] + HH) / (2 * HH); u = 1 - u if down else u
        b = base.copy(); s = 1 + amp * .07 * math.sin(t * 11) + amp * .05 * math.sin(t * 17 + 1)
        b[:, 0] = b[:, 0] * s + u ** 2 * (amp * .025 * math.sin(t * 7.3) + lean); b[:, 1] *= s
        o.data.vertices.foreach_set("co", b.ravel()); o.data.update()
    return o, m, lick

def pine(x, y, z, h, m, rnd, seg=9):
    v = []; f = []; L = 9
    for j in range(L):
        a = j / L; r = h * .24 * (1 - a) ** .9; zz = z + h * (.1 + .9 * a); b = len(v)
        for i in range(seg):
            an = 2 * math.pi * i / seg + j; q = r * rnd.uniform(.7, 1.15); v.append((x + q * math.cos(an), y + q * math.sin(an), zz - h * .035 * rnd.random()))
        v.append((x, y, zz + h * .2)); f += [(b + i, b + (i + 1) % seg, b + seg) for i in range(seg)]
    return v, f
def pines(items, m, seed=1):
    rnd = random.Random(seed); V = []; F = []
    for x, y, z, h in items:
        v, f = pine(x, y, z, h, m, rnd); k = len(V); V += v; F += [tuple(i + k for i in q) for q in f]
    return link("pines", V, F, m)
