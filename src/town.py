"""The night town. Every window is a bar like the cursor. The hero window is the world origin and never moves in the picture."""
from rig import *
import timeline as TL
SL = .115; D0, D1 = 30.0, 285.0
def ease(u): u = min(1, max(0, u)); return u * u * u * (u * (6 * u - 15) + 10)
def dist(f):
    u = ease((f - 30) / 195); return D0 * (D1 / D0) ** u
def blink(ph, f): 
    """light 0..1 of a cursor with phase ph (in frames) at frame f"""
    x = np.mod(f - ph, 30); return np.clip(np.minimum(x + 1, 16 - x) / 1.5, 0, 1)

def _haze(col, rough=.85, bump=0, snow=False):
    m = mat(col, rough, bump=bump, bscale=1.5, var=.25 if bump else 0); nt = m.node_tree; n = nt.nodes; l = nt.links; o = [q for q in n if q.type == 'OUTPUT_MATERIAL'][0]; p = n[m["p"]]
    cd = n.new("ShaderNodeCameraData"); mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 260; mr.inputs[2].default_value = 2600; mr.inputs[4].default_value = .92; l.new(cd.outputs["View Distance"], mr.inputs[0])
    e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (.018, .050, .068, 1); x = n.new("ShaderNodeMixShader"); l.new(mr.outputs[0], x.inputs[0]); l.new(p.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m

def _street(m, out):
    nt = m.node_tree; n = nt.nodes; l = nt.links; p = n[m["p"]]; a = n.new("ShaderNodeAttribute"); a.attribute_name = "gh"; mr = n.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHERSTEP'; mr.inputs[1].default_value = 0; mr.inputs[2].default_value = 17; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; l.new(a.outputs["Fac"], mr.inputs[0])
    k = n.new("ShaderNodeMath"); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 0; l.new(mr.outputs[0], k.inputs[0]); p.inputs["Emission Color"].default_value = (1, .42, .14, 1); l.new(k.outputs[0], p.inputs["Emission Strength"]); out.append(k); return m

def ground_h(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    return -22 + 14 * (fbm(x * .006 + 3, y * .006 + 1, 4, 3) - .44) * np.clip(np.hypot(x, y) / 60, 0, 1) + 16 * np.clip((np.abs(x + 20) - 90) / 160, 0, 1.6) * np.clip((y + 60) / 300, 0, 1) - 10 * np.clip((y - 420) / 200, 0, 1)

def town():
    cam = Cam(D=D0, h=SL * D0, blur=.05, clip=60000); rnd = random.Random(77); W = []; V = []; F = []; RV = []; RF = []; MI = []; frames = []
    walls = [(.075, .095, .105), (.055, .078, .092), (.095, .082, .072), (.045, .065, .078), (.082, .10, .095)]
    GH = []
    def bx(x0, x1, y0, y1, z0, z1, mi, V=V, F=F, MI=MI, g=0):
        GH.extend([z0 - g] * 4 + [z1 - g] * 4)
        k = len(V); V += [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)]; F += [tuple(i + k for i in q) for q in _BF_]; MI += [mi] * 6
    def roof(x0, x1, y0, y1, z, kind, top_g=0):
        k = len(RV)
        if kind == 0: RV.extend([(x0 - .1, y0 - .1, z + .01), (x1 + .1, y0 - .1, z + .01), (x1 + .1, y1 + .1, z + .01), (x0 - .1, y1 + .1, z + .01), (x0 - .1, y0 - .1, z + .28), (x1 + .1, y0 - .1, z + .28), (x1 + .1, y1 + .1, z + .28), (x0 - .1, y1 + .1, z + .28)]); RF.extend([tuple(i + k for i in q) for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))])
        else:
            h = (y1 - y0) * .42; ym = (y0 + y1) / 2; RV.extend([(x0 - .2, y0 - .3, z - .1), (x1 + .2, y0 - .3, z - .1), (x1 + .2, ym, z + h), (x0 - .2, ym, z + h), (x1 + .2, y1 + .3, z - .1), (x0 - .2, y1 + .3, z - .1)]); RF.extend([tuple(i + k for i in q) for q in ((0, 1, 2, 3), (3, 2, 4, 5))])
            GH.extend([z - top_g] * 6); j = len(V); V.extend([(x0, y0, z), (x0, y1, z), (x0, ym, z + h - .1), (x1, y0, z), (x1, y1, z), (x1, ym, z + h - .1)]); F.extend([(j, j + 1, j + 2), (j + 3, j + 5, j + 4)]); MI.extend([0, 0])
    def house(x, y, w, d, g, top, mi, near, hero=False):
        bx(x - w / 2, x + w / 2, y, y + d, g - 6, top, mi, g=g); roof(x - w / 2, x + w / 2, y, y + d, top, 0 if hero or top - g > 24 or rnd.random() < .45 else 1, g)
        if rnd.random() < .5: a = x + rnd.uniform(-.3, .3) * w; bx(a, a + .7, y + d * .6, y + d * .6 + .7, top, top + rnd.uniform(1.4, 3), mi, g=g)
        px = rnd.choice((.72, .85, 1.0, 1.2)); pz = rnd.choice((2.2, 2.4, 2.7)); nx = max(1, int((w - .9) / px)); lit = rnd.uniform(.30, .92); hh = min(.74, pz * .30); z = top - 1.35
        if hero: px, pz, nx, lit, hh = 1.0, 2.5, 3, .5, HH; z = 2 * pz
        while z > g + 1.2:
            for i in range(nx):
                wx = x + (i - (nx - 1) / 2) * px; h0 = hero and i == 1 and abs(z) < .01
                if near: frames.append((wx, y - .001, z, HW + .045, hh + .06))
                if h0 or rnd.random() < lit: W.append((wx, y - .03, z, HW, hh, h0))
                elif near: W.append((wx, y - .02, z, HW, hh, None))
            z -= pz
    house(0, .031, 3.7, 4.2, -22, 7.0, 1, True, True)
    y = -D1 * .80
    while y < 640:
        dcam = D1 + y; half = .19 * dcam + 14; x = -.06 * dcam - half; d = rnd.uniform(5, 9)
        while x < -.06 * dcam + half:
            w = rnd.uniform(4.2, 11); cx = x + w / 2; g = float(ground_h(cx, y)); yy = y + rnd.uniform(-1.5, 1.5); H = rnd.choice((8, 10, 12, 14, 17, 21)) * rnd.uniform(.85, 1.15) + (12 if rnd.random() < .05 else 0); top = g + H
            if yy < 6: top = min(top, max(-yy, 0) * SL - 5.0 + (3 if abs(cx) > 25 else 0) if yy < -1 else 5.5)
            if abs(cx) < w / 2 + 2.6 and abs(yy - 1) < d + 4.5: x += w + .5; continue
            if top > g + 3 and rnd.random() > .06: house(cx, yy, w, d, g, top, rnd.randrange(5), abs(yy) < 60 and abs(cx) < 45)
            x += w + (rnd.uniform(.05, .5) if rnd.random() < .72 else rnd.uniform(2, 5))
        y += d + rnd.uniform(4, 8)
    b = link("houses", V, F); 
    ga = b.data.attributes.new('gh', 'FLOAT', 'POINT'); ga.data.foreach_set('value', np.array(GH, np.float32)); street = []
    for c in walls: b.data.materials.append(_street(_haze(c, .85, .3), street))
    b.data.polygons.foreach_set("material_index", MI); link("roofs", RV, RF, _haze((.135, .19, .235), .9, .6))
    quads(frames, _haze((.022, .035, .042), .3))
    grid(lambda a, c: (a, c, ground_h(a, c)), np.linspace(-420, 380, 160), np.linspace(-D1 - 5, 760, 180), _haze((.06, .085, .10), .95))
    link("sea", [(-9000, 620, -31), (9000, 620, -31), (9000, 9000, -31), (-9000, 9000, -31)], [(0, 1, 2, 3)], _haze((.006, .02, .028), .25))
    # hills behind the bay
    xs = np.arange(-1500, 1501, 12.); hz = -31 + 190 * np.clip((xs - 80) / 900, 0, 1) ** .8 * (.45 + .8 * fbm(xs * .006, 0 * xs, 9)) + 90 * np.clip((-xs - 560) / 500, 0, 1) * (.4 + fbm(xs * .008, 0 * xs, 5)); m = mat((0, 0, 0), 1, spec=0, emit=(.010, .029, .041), es=1); m.cycles.emission_sampling = 'NONE'
    link("hills", [(x, 2300, -40) for x in xs] + [(x, 2300, z) for x, z in zip(xs, hz)], [(i, i + 1, len(xs) + i + 1, len(xs) + i) for i in range(len(xs) - 1)], m)
    # windows with one colour each, set for every frame
    A = np.array([(a, q, c, e, f_) for a, q, c, e, f_, _ in W]); hero = [i for i, q in enumerate(W) if q[5] is True][0]; never = np.array([q[5] is None for q in W]); n = len(W); r = np.random.default_rng(5)
    m, nt, o = __import__("rig")._nt("win"); e = nt.nodes.new("ShaderNodeEmission"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "c"; nt.links.new(at.outputs["Color"], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    q = quads([w[:5] for w in W], m); ca = q.data.attributes.new("c", 'FLOAT_COLOR', 'FACE')
    ph = r.uniform(0, 30, n); ph[hero] = 0; pal = np.array([(1, .56, .22), (1, .46, .15), (1, .66, .34), (1, .74, .48), (.45, .80, .95)]); col = pal[r.choice(5, n, p=[.42, .22, .2, .10, .06])]; k = r.uniform(2.2, 6.5, n); k[hero] = 7; col[hero] = WARM
    R = np.hypot(A[:, 0], np.hypot(A[:, 1] * .35, A[:, 2])); on = 44 + 26 * np.log1p(R / 3.0) + r.uniform(0, 26, n); on = np.minimum(on, 215); rank = r.random(n); off0 = r.uniform(0, 1, n)
    q["n"] = int((~never).sum()); print("WINDOWS", q["n"], "houses", len(MI) // 6, flush=True)
    p = point((0, -.6, 0), 24, r=.3); mo = sun((.45, .55, -.62), .36, (.42, .70, 1.0), .03); sky((.026, .074, .094), (.004, .013, .021), .10)
    # stars live in picture positions of the last camera; sky is above the horizon at z = SL * D0
    st = []; rr = random.Random(4); S = (8000 + D1) / D1
    for i in range(300): kx = D1 / D0; X, Z = rr.uniform(-7.2, 4) * kx, rr.uniform(SL * D0 + .25, 9) * kx; s_ = (.0055 + .010 * rr.random() ** 4) * kx * S; st.append((CX + (X - CX) * S, 8000, SL * D1 + (Z - SL * D1) * S, s_, s_))
    quads(st, emis((.75, .88, 1), 1.4, False))
    g = np.zeros((n, 4), np.float32); g[:, 3] = 1
    def anim(t):
        f = round(t * 30); D = dist(f); cam.at(CX, SL * D, D); cam.o.data.dof.use_dof = False
        s = ease((f - 165) / 75); a = blink(np.where(ph > 15, ph - 30, ph) * (1 - s), f) * (f >= on)
        base = f - f % 30
        if f >= 300: keep = TL.KEEP.get(base, 0); a = a * ((rank < keep) | (np.arange(n) == hero))
        lv = .085 * ease((f - 60) / 150) * (1 if f < 285 else .45 if f < 315 else .10 if f < 345 else 0)
        for s_k in street: s_k.inputs[1].default_value = lv
        a[never] = 0; a[hero] = blink(0, f) if f < 420 else 0
        gain = 1 + .5 * ease((f - 60) / 165); g[:, :3] = col * (k * a * gain)[:, None]; g[hero, :3] = np.array(WARM) * (7 + 14 * ease((f - 60) / 165) + 26 * ease((f - 270) / 90)) * a[hero]; ca.data.foreach_set("color", g.ravel()); q.data.update(); p.data.energy = (24 + 420 * ease((f - 270) / 90)) * a[hero]
    return anim
_BF_ = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
