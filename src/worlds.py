"""Every world is built around the same bar. A builder returns anim(t) with t in seconds since the blink."""
from rig import *

def _noop(t): pass

def door():
    cam = Cam(D=14, h=1.5, blur=.10)
    wall = mat((.10, .17, .19), .75, bump=.35, bscale=3, var=.12); trim = mat((.22, .34, .36), .45, bump=.1)
    wood = mat((.16, .085, .045), .28, bump=.5, bscale=5, stretch=(6, .35, 1), var=.45, coat=.15)
    x0, x1, zt = -.07, .74, HH
    for a in [(-14, x0, 0, .12, -HH, 9), (x1, 9, 0, .12, -HH, 9), (x0, x1, 0, .12, zt, 9)]: box(*a, wall)
    box(.07, x1, .02, .07, -HH, zt, mat((.20, .33, .35), .4), .01)              # door leaf
    for z0, z1 in ((-.56, -.05), (.10, .60)): box(.17, .64, .0, .03, z0, z1, trim, .012)
    ball(.028, (.14, -.03, -.02), mat((.8, .55, .25), .2, 1))
    for a in [(x0 - .10, x0, -.04, .0, -HH, zt + .10), (x1, x1 + .10, -.04, 0, -HH, zt + .10), (x0, x1, -.04, 0, zt, zt + .10)]: box(*a, trim, .012)
    box(-14, x0 - .10, -.03, 0, -HH, -HH + .16, trim); box(x1 + .1, 9, -.03, 0, -HH, -HH + .16, trim)
    for i in range(46):
        a = -9 + i * .42; box(a, a + .41, -14, 0, -HH - .1, -HH, wood, .006)
    box(-7.6, -7.4, -14, .1, -HH, 9, wall); 
    o, m = bar(k=9, y=.06)
    s = spot((.02, 1.3, .98), (0, -3, -1.1), 420, 1.6, r=.05); point((-.02, -.10, 0), 1.6, r=.05)
    # a small chair, someone was here
    ch = mat((.34, .17, .08), .4)
    cx, cy = -2.55, -1.1
    for dx in (0, .42):
        box(cx + dx, cx + dx + .045, cy, cy + .045, -HH, -.28, ch); box(cx + dx, cx + dx + .045, cy + .42, cy + .465, -HH, .30, ch)
    box(cx - .02, cx + .485, cy - .02, cy + .48, -.30, -.25, ch, .01)
    for z in (-.02, .12, .25): box(cx, cx + .46, cy + .43, cy + .455, z, z + .06, ch)
    area((-3, -9, 5), (0, 0, -.6), 330, 4); point((.35, -1.5, .3), 9, r=.4); ambient((.004, .012, .018), 1)
    return lambda t: cam.at(CX + .25 * t, 1.5)

def match():
    cam = Cam(D=15, h=.7, blur=.55); rnd = random.Random(4)
    wd = mat((.52, .33, .17), .7, bump=.4, bscale=14, stretch=(5, 5, .4), var=.25); hd = mat((.42, .055, .035), .75, bump=.5, bscale=30); gone = mat((.03, .02, .02), .9, bump=.8, bscale=20)
    for y, off in ((0, 0), (2.4, .33), (5, .1)):
        for i in range(-14, 12):
            x = i * .66 + off; hero = (y == 0 and i == 0); dz = 0 if hero else rnd.uniform(-.16, .12); lean = 0 if hero else rnd.uniform(-.022, .022)
            b = box(-.075, .075, -.075, .075, -4.6, 0, wd, .012); b.location = (x, y, -.86 + dz - 2.3); b.rotation_euler = (0, lean, 0)
            h = ball(.125, (x + lean * 2.3, y, -.80 + dz), gone if hero else hd, (1, 1, 1.45))
    box(-12, 9, -2, 9, -6, -4.4, mat((.05, .075, .08), .5, bump=.4))
    f, m, lick = flame(.155, 3.6); p = point((0, -.05, .1), 200, r=.22); p2 = point((0, -1.5, .3), 90, r=.4)
    area((-6, -4, 7), (0, 1, -2), 260, 5); ambient((.004, .011, .018), 1)
    def anim(t):
        g = 1 + 1.3 * math.exp(-t * 9); lick(t + .1, 1 + 2 * math.exp(-t * 6)); setk(m, 3.6 * g); p2.data.energy = 90 * g; p.data.energy = 210 * g * (1 + .05 * math.sin(t * 13)); cam.at(CX + .3 * t, .7)
    return anim

def _candle():
    cam = Cam(D=15, h=1.5, blur=.45)
    wax = mat((.88, .66, .46), .5, bump=.12, bscale=3); brass = mat((.90, .46, .17), .30, 1, bump=.08)
    lathe([(0, -4.1), (.60, -4.1), (.60, -1.05), (.585, -.93), (.55, -.90), (.46, -.99), (.2, -1.04), (0, -1.05)], wax, 72)
    rnd = random.Random(2)
    for a, L in ((-2.2, 1.1), (-1.25, .65), (-.7, 1.7), (-2.9, .5)):
        x, y = .60 * math.cos(a), .60 * math.sin(a); tube([(x, y, -.95), (x * 1.02, y * 1.02, -.95 - L * .6), (x * 1.03, y * 1.03, -.95 - L)], .05, wax); ball(.075, (x * 1.03, y * 1.03, -.95 - L), wax, (1, 1, 1.3))
    tube([(0, 0, -1.05), (.005, 0, -.8), (.02, 0, -.62)], .022, mat((.02, .015, .01), .9))
    lathe([(0, -4.16), (1.55, -4.16), (1.75, -3.95), (1.78, -3.95), (1.6, -4.24), (0, -4.28)], brass, 90)
    lathe([(.63, -4.15), (.72, -4.12), (.72, -3.75), (.63, -3.72)], brass, 72)
    t = [(1.72 + .38 * math.cos(a) + .3, -.2, -3.85 + .38 * math.sin(a)) for a in np.linspace(0, 6.28, 40)]; tube(t, .06, brass, True)
    box(-14, 12, -9, 5, -4.6, -4.28, mat((.11, .06, .035), .35, bump=.5, bscale=3, stretch=(.4, 5, 1), var=.4, coat=.1))
    box(-16, 14, 5, 5.2, -6, 12, mat((.07, .13, .15), .85, bump=.4, bscale=1.2, var=.2))
    area((-7, -3, 6), (0, 0, -2), 230, 3.5); ambient((.004, .011, .018), 1)
    return cam

def candle():
    cam = _candle(); f, m, lick = flame(.17, 3.4); p = point((0, -.05, .05), 520, r=.2); point((.2, -1.6, -1.3), 14, (1, .50, .2), .4)
    def anim(t):
        w = max(0, (t - 1.18) / .3); lick(t, 1 + 3 * w, .28 * w); p.data.energy = 520 * (1 + .04 * math.sin(t * 12) + .03 * math.sin(t * 19)) * (1 - .35 * w); setk(m, 3.4 * (1 - .3 * w)); cam.at(CX + .2 * t, 1.5)
    return anim

def smoke():
    cam = _candle(); e = emis((1, .22, .04), 1.0); ball(.03, (.02, -.02, -.61), e, seg=16); p = point((0, -.1, -.6), 1, (1, .25, .05), .05)
    a = area((4.5, -2, 4), (0, 0, -1), 90, 3.0)
    def anim(t):
        g = math.exp(-t * 3.0); setk(e, 12 * g); p.data.energy = 5 * g; cam.at(CX + .2 * (t + 1.5), 1.5)
    return anim

def _sea(z, k=.35, y1=5000, s=1.0, rough=.12):
    m, nt, o = __import__("rig")._nt("sea"); n = nt.nodes; l = nt.links
    p = n.new("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = (.004, .018, .026, 1); p.inputs["Roughness"].default_value = rough; p.inputs["IOR"].default_value = 1.33
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.35 * s, 1.1 * s, 1); l.new(tc.outputs["Object"], mp.inputs[0]); mp.name = "MP"
    t = n.new("ShaderNodeTexNoise"); t.noise_dimensions = '4D'; t.inputs["Scale"].default_value = 1.0; t.inputs["Detail"].default_value = 5; t.name = "T"; l.new(mp.outputs[0], t.inputs["Vector"])
    b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = k; b.inputs["Distance"].default_value = 1.0 / s; l.new(t.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"]); l.new(p.outputs[0], o.inputs[0])
    link("sea", [(-6000, -200, z), (6000, -200, z), (6000, y1, z), (-6000, y1, z)], [(0, 1, 2, 3)], m)
    return lambda t: setattr(t_in(m), "default_value", t)
def t_in(m): return m.node_tree.nodes["T"].inputs["W"]

def lighthouse():
    cam = Cam(D=60, h=-.55, blur=.05); w = _sea(-1.75, .30, s=.9)
    m = mat((.8, .8, .8), .6, emit=(1, .60, .27), es=1.6); red = mat((.35, .05, .03), .6, emit=(1, .2, .05), es=.25)
    lathe([(.085, -HH), (.062, .52), (.09, .525), (.09, .55), (.0, .55)], m, 40)
    lathe([(.0874, -.35), (.0775, .02)], red, 40)
    ball(.055, (0, 0, .63), emis((1, .75, .42), 34), (1, 1, 1.35), 24); lathe([(.085, .70), (.0, .78)], red, 24)
    rk = mat((.03, .045, .05), .8, bump=1, bscale=5)
    def isl(U, V): r = np.hypot(U / 2.9, V / 1.6); return U + .4, V, -1.80 + (1.16 * np.clip(1 - r, 0, 1) ** .55) * (.75 + .5 * fbm(U * 1.6 + 5, V * 1.6, 2)) * (1.12)
    grid(isl, np.linspace(-3, 3, 90), np.linspace(-1.7, 1.7, 50), rk, False)
    box(.28, .62, -.12, .12, -.80, -.56, mat((.5, .5, .5), .7)); link("roof", [(.24, -.15, -.56), (.66, -.15, -.56), (.66, .15, -.56), (.24, .15, -.56), (.24, 0, -.42), (.66, 0, -.42)], [(0, 1, 5, 4), (3, 2, 5, 4), (0, 3, 4), (1, 2, 5)], red)
    quads([(.37, -.13, -.68, .03, .045)], emis(WARM, 5))
    p = point((0, -.9, .63), 260, r=.1); stars(4000, 380, -.3, 6.7, 60, -.55, k=1.0)
    area((-30, 10, 30), (0, 0, 0), 5000, 14)
    sky((.016, .050, .068), (.003, .010, .018), .13)
    def anim(t): w(t * .5); cam.at(CX + .35 * t, -.55)
    return anim

def hourglass():
    cam = Cam(D=15, h=.6, blur=.4); g = glass((.97, .985, .98), .015, 1.5, .015); zb, zt = -2.55, 4.03; zn = HH
    def R(z):
        d = abs(z - zn); return .11 + 1.62 * (1 - math.cos(math.pi * min(d / 2.05, 1))) / 2 if d < 2.05 else 1.73 * math.sqrt(max(0, 1 - ((d - 2.05) / 1.32) ** 4 * .35))
    zs = np.linspace(zb, zt, 90); lathe([(R(z), z) for z in zs], g, 96); lathe([(max(R(z) - .07, .06), z) for z in zs], glass((1, 1, 1), .02, 1.2), 96)
    sand = mat((.80, .50, .24), .85, bump=.9, bscale=70, emit=(1, .5, .2), es=.05)
    pr = [(1e-6, zb + .02)] + [(max(R(z) - .09, .02), z) for z in np.linspace(zb + .02, -2.0, 14)]; top = [(r, -HH - .8 * r) for r in np.linspace(1.55, 0, 24)]
    lathe(pr + [(max(r, 1e-6), max(z, -2.0)) for r, z in top], sand, 96)
    up = [(max(R(z) - .09, .02), z) for z in np.linspace(zn + .02, 2.45, 26)]; lathe(up + [(max(r, 1e-6), 2.45 - .75 * (1 - r / 1.62) ** 1.0) for r in np.linspace(1.5, 0, 16)], sand, 96)
    s = emis((1, .62, .27), 7); st = lathe([(.058, -HH), (.05, -.3), (.055, .3), (HW, HH)], s, 24)
    wd = mat((.10, .05, .028), .32, bump=.35, bscale=4, stretch=(1, 1, 8), var=.4, coat=.4); br = mat((.92, .47, .18), .24, 1)
    for a, b in ((zb - .42, zb), (zt, zt + .42)): cyl(2.25, a, b, wd, b=.09, seg=96); cyl(1.85, a - .03, b + .03, br, b=.02, seg=96)
    for a in (.12, 3.02, 1.35): cyl(.085, zb, zt, br, (2.0 * math.cos(a), 2.0 * math.sin(a), 0))
    box(-14, 12, -8, 9, zb - .8, zb - .42, mat((.045, .06, .065), .25, bump=.3, bscale=2, coat=.3)); box(-20, 20, 9, 9.2, -8, 14, mat((.05, .10, .12), .9, var=.3, bscale=.5, bump=.2))
    p = point((0, -.35, -.2), 60, r=.12); point((0, -.3, -.45), 20, r=.1)
    area((-7, -3, 6), (0, 0, 1), 420, 3, sy=6); area((6, 4, 5), (0, 0, 1), 260, 2, (.4, .8, 1), sy=5)
    def anim(t): p.data.energy = 60 * (1 + .05 * math.sin(40 * t)); cam.at(CX + .3 * t, .6)
    return anim

def clock():
    cam = Cam(D=15, h=.3, blur=.4); z0 = -.80; enam = mat((.02, .11, .12), .22, coat=.6); br = mat((.92, .47, .18), .24, 1); face = mat((.022, .035, .045), .5)
    def disc(r, y0, y1, m, seg=128, b=.05): o = cyl(r, y0, y1, m, seg=seg, b=b); o.rotation_euler = (-math.pi / 2, 0, 0); o.location = (0, 0, z0); return o
    disc(2.35, .12, 1.5, enam, b=.18); disc(2.08, .04, .2, face)
    tube([(2.2 * math.cos(a), 0, z0 + 2.2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 128, endpoint=False)], .15, br, True)
    tick = mat((.75, .70, .58), .5, emit=(1, .7, .4), es=.05)
    for i in range(60):
        a = i / 60 * 2 * math.pi; big = i % 5 == 0; L = .20 if big else .07; w = .032 if big else .01
        b = box(-w, w, -.012, .012, -L / 2, L / 2, tick); b.location = (1.86 * math.sin(a), .02, z0 + 1.86 * math.cos(a)); b.rotation_euler = (0, a, 0)
    bar(k=7, y=-.06); point((0, -.35, 0), 26, r=.15)
    h = box(-.055, .055, -.01, .01, -.1, 1.02, br, .01); h.location = (0, -.02, z0); h.rotation_euler = (0, math.radians(-122), 0)
    s = box(-.012, .012, -.006, .006, -.35, 1.6, mat((.6, .1, .05), .4)); s.location = (0, -.1, z0); disc(.12, -.13, -.02, br, 40, .02)
    # the ends of a box are not at its origin: move the mesh so it turns around the centre
    for o, c in ((h, .46), (s, .625)):
        o.data.transform(__import__("mathutils").Matrix.Translation((0, 0, c)))
    for sx in (-1, 1):
        q = ball(.78, (sx * 1.35, .75, z0 + 2.72), br, (1, 1, .72)); q.rotation_euler = (0, sx * .5, 0); cyl(.07, 0, .6, br, (sx * 1.1, .75, z0 + 2.15))
        f = cyl(.13, -.75, 0, br, (0, .7, 0), r2=.2); f.rotation_euler = (0, sx * -.5, 0); f.location = (sx * 1.35, .7, z0 - 2.02)
    tube([(.55 * math.cos(a), .75, z0 + 3.1 + .55 * math.sin(a)) for a in np.linspace(0, math.pi, 24)], .06, br); cyl(.05, 0, 1.0, br, (0, .75, z0 + 2.3)); ball(.16, (0, .75, z0 + 3.25), br)
    box(-14, 12, -7, 5, -4.0, -3.55, mat((.11, .06, .035), .3, bump=.4, bscale=3, stretch=(.4, 5, 1), var=.4, coat=.2)); box(-20, 20, 6, 6.2, -8, 14, mat((.055, .11, .13), .9, var=.2, bscale=.6, bump=.2))
    area((-7, -5, 6), (0, 0, 0), 420, 3); area((6, 2, 4), (0, 0, 0), 120, 2)
    def anim(t):
        k = 0 if t < .5 else 1; u = min(1, (t - .5 * k) / .07); e = 1 + .35 * math.exp(-18 * (t - .5 * k)) * math.sin(60 * (t - .5 * k)); a = math.radians(205 + 6 * (k - 1 + u * e)); s.rotation_euler = (0, a, 0); cam.at(CX + .3 * t, .3)
    return anim

def piano():
    cam = Cam(D=13, h=-3.6, blur=.35); wh = mat((.78, .77, .72), .16, coat=.5); bk = mat((.012, .012, .014), .16, coat=.6); lac = mat((.006, .010, .012), .07, coat=1)
    pitch = .345; pat = [1, 1, 0, 1, 1, 1, 0]; e = emis(WARM, 6)
    keys = []
    for i in range(-22, 13):
        x = i * pitch + pitch / 2; keys.append(box(x - pitch / 2 + .008, x + pitch / 2 - .008, .12, .6, -1.85, HH + .1, wh, .018))
    hero = None
    for i in range(-22, 13):
        if pat[(i + 22 + 6) % 7] == 0 and i != -1: continue
        x = i * pitch + pitch
        if i == -1: hero = box(-HW, HW, 0, .3, -HH, HH, e)
        else: box(x - .078, x + .078, .0, .4, -HH, HH + .1, bk, .02)
    box(-9, 6, .05, .7, HH + .1, HH + .17, mat((.25, .02, .02), .95, sheen=.6)); box(-9, 6, -.25, .8, -2.35, -1.90, lac, .04)
    b = box(-9, 6, -.05, .1, HH + .17, 5.5, lac); link("lid", [(-9, -.02, HH + .17), (6, -.02, HH + .17), (6, -1.6, 5.0), (-9, -1.6, 5.0)], [(0, 1, 2, 3)], lac); box(-9, 6, -1.9, -1.4, 5.0, 5.25, lac, .05)
    box(-9, 6, -.2, .8, -12, -2.35, mat((.008, .013, .016), .2, coat=.5))
    p = point((0, -.9, 0), 30, r=.12); area((-8, -6, 7), (-2, 0, 0), 420, 3.5, gl=False); area((4.5, -7, -5), (0, 0, -1), 60, 2, gl=False)
    def anim(t):
        d = .07 * (1 - math.exp(-t * 40)) * (1 if t < .75 else 0); hero.location.y = .15 + d; p.data.energy = 30 + 25 * math.exp(-t * 5); cam.at(CX + .3 * t, -3.6)
    return anim

def record():
    cam = Cam(D=13, h=4.0, blur=.55); m, nt, o = __import__("rig")._nt("vinyl"); n = nt.nodes; l = nt.links; zr = -HH - .01; cx, cy = -4.4, 1.6
    p = n.new("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = (.012, .013, .015, 1); p.inputs["Roughness"].default_value = .23; p.inputs["Specular IOR Level"].default_value = .8
    tc = n.new("ShaderNodeTexCoord"); vl = n.new("ShaderNodeVectorMath"); vl.operation = 'LENGTH'; l.new(tc.outputs["Object"], vl.inputs[0])
    a = n.new("ShaderNodeMath"); a.operation = 'MULTIPLY'; a.inputs[1].default_value = 62; l.new(vl.outputs["Value"], a.inputs[0])
    s = n.new("ShaderNodeMath"); s.operation = 'SINE'; l.new(a.outputs[0], s.inputs[0])
    b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .55; b.inputs["Distance"].default_value = .03; l.new(s.outputs[0], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"]); l.new(p.outputs[0], o.inputs[0])
    disc = cyl(6.6, -.12, 0, m, (cx, cy, zr), 200, b=.03); lab = cyl(2.1, 0, .012, mat((.62, .24, .07), .6), (cx, cy, zr), 120); dot = cyl(.22, .012, .02, mat((.9, .75, .5), .6), (cx + 1.3, cy, zr), 40)
    for r in (3.1, 4.75): 
        q = tube([(cx + r * math.cos(t), cy + r * math.sin(t), zr) for t in np.linspace(0, 6.283, 200)], .012, mat((.03, .03, .035), .15), True)
    cyl(.07, 0, .3, mat((.8, .8, .8), .15, 1), (cx, cy, zr))
    box(-20, 16, -12, 20, zr - .8, zr - .25, mat((.05, .07, .075), .8, bump=.3, var=.2))
    e = emis(WARM, 8); lathe([(.012, -HH), (.045, -.60), (HW, -.40), (HW, HH)], e, 24)
    sil = mat((.62, .60, .56), .22, 1); bl = mat((.02, .022, .025), .3, coat=.4)
    hd = box(-.34, .34, -.30, .85, HH, HH + .42, bl, .05); box(-.26, .26, -.33, -.28, HH + .06, HH + .34, mat((.7, .45, .16), .3, 1), .02)
    tube([(0, .8, HH + .30), (.1, 1.6, HH + .42), (1.2, 5.5, HH + .7), (3.4, 9.5, HH + .7)], .14, sil)
    p2 = point((0, -.45, -.25), 38, r=.08); area((-9, 8, 7), (-1, 0, -1), 900, 2.2); area((6, 6, 6), (0, 0, -1), 260, 1.2)
    def anim(t):
        g = t * 3.5; dot.location = (cx + 1.3 * math.cos(1 - g), cy + 1.3 * math.sin(1 - g), zr); cam.at(CX + .3 * t, 4.0 + .15 * t)
    return anim

def thermo():
    cam = Cam(D=15, h=.8, blur=.45); wd = mat((.44, .36, .25), .6, bump=.35, bscale=3, stretch=(6, 1, .5), var=.25)
    box(-1.05, 1.05, .12, .4, -2.7, 5.0, wd, .12); pl = mat((.05, .10, .115), .8, bump=.6, bscale=2, stretch=(.3, 1, 7), var=.35)
    for i in range(14): box(-13, 10, 1.4, 1.7, -8 + i * 1.25, -8 + i * 1.25 + 1.22, pl, .03)
    e = emis((1, .40, .13), 6); setb = ball(.34, (0, -.02, -1.35), e); link_ = cyl(HW, -1.2, -HH, emis((1, .40, .13), 1.2), seg=24); col = cyl(HW, -HH, HH, e, seg=24)
    g = glass((.98, 1, 1), .02, 1.45, .02); lathe([(.001, -1.78), (.25, -1.72), (.42, -1.35), (.25, -1.03), (.13, -.92), (.13, 4.2), (.08, 4.32), (.001, 4.35)], g, 48)
    tk = mat((.03, .035, .04), .6)
    for i in range(46):
        z = -.75 + i * .1062; big = i % 7 == 0; L = .42 if big else .2
        for sx in (-1, 1): box(min(sx * .26, sx * (.26 + L)), max(sx * .26, sx * (.26 + L)), .10, .13, z - .011 - .008 * big, z + .011 + .008 * big, tk)
    sn = mat((.75, .82, .88), .8, sss=.2, bump=.5, bscale=6)
    def cap(U, V): return U, V, 5.0 + .42 * np.clip(1 - (np.abs(U) / 1.18) ** 4, 0, 1) ** .5 * np.clip(1 - (np.abs(V - .25) / .36) ** 4, 0, 1) ** .5 * (.8 + .5 * vnoise(U * 2 + 7, V * 2, 1)) - .02
    grid(cap, np.linspace(-1.18, 1.18, 60), np.linspace(-.12, .62, 24), sn)
    for z in (-2.05, 4.55): 
        q = cyl(.07, 0, .06, mat((.7, .5, .25), .3, 1), (0, .12, z), 24); q.rotation_euler = (math.pi / 2, 0, 0)
    p = point((0, -.5, 0), 34, r=.15); point((0, -.6, -1.35), 14, (1, .4, .13), .2)
    area((-7, -5, 7), (0, 0, 1), 480, 3); ambient((.006, .016, .026), 1)
    def anim(t):
        u = max(0, (t - .56) / .27); k = min(1, u * u); s = (2 * HH + 3.4 * k) / (2 * HH); col.scale.z = s; col.location.z = -HH + HH * s; p.data.energy = 34 * (1 + 2 * k); p.location.z = 1.7 * k; cam.at(CX + .3 * t, .8)
    return anim

def _puff():
    """soft smoke: every ball fades out at its edge, a noise breaks the shape"""
    m, nt, o = __import__("rig")._nt("puff"); n = nt.nodes; l = nt.links; df = n.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (.75, .73, .71, 1); tl = n.new("ShaderNodeBsdfTranslucent"); tl.inputs[0].default_value = (.75, .73, .71, 1); d = n.new("ShaderNodeMixShader"); d.inputs[0].default_value = .45; l.new(df.outputs[0], d.inputs[1]); l.new(tl.outputs[0], d.inputs[2]); t = n.new("ShaderNodeBsdfTransparent"); x = n.new("ShaderNodeMixShader")
    lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.6; nz.inputs["Detail"].default_value = 6; l.new(tc.outputs["Object"], nz.inputs["Vector"])
    a = n.new("ShaderNodeMath"); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .9; a.inputs[2].default_value = -.45; l.new(nz.outputs[0], a.inputs[0]); b = n.new("ShaderNodeMath"); b.operation = 'ADD'; l.new(lw.outputs["Facing"], b.inputs[0]); l.new(a.outputs[0], b.inputs[1])
    r = n.new("ShaderNodeMapRange"); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = -.30; r.inputs[2].default_value = .52; r.inputs[3].default_value = .60; C.scene.cycles.transparent_max_bounces = 64; l.new(b.outputs[0], r.inputs[0]); l.new(r.outputs[0], x.inputs[0]); l.new(d.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m

def rocket():
    cam = Cam(D=18, h=-1.0, blur=.03); wh = mat((.72, .72, .68), .35, coat=.4); rd = mat((.45, .07, .035), .35, coat=.4); br = mat((.6, .4, .2), .3, 1)
    z = HH + .16; lathe([(.20, z), (.36, z + .5), (.40, z + 1.2), (.33, z + 1.95), (.0, z + 2.95)], None, 64).data.materials.append(wh)
    lathe([(.345, z + 1.90), (.24, z + 2.4), (.1, z + 2.78), (0, z + 2.99)], rd, 64); lathe([(.13, z - .16), (.17, z - .1), (.10, z + .1)], br, 40)
    for a in (-2.6, -.55, 1.57): 
        c, s = math.cos(a), math.sin(a); q = [(.30, .75), (.70, .15), (.74, -.28), (.20, .10)]; v = []
        for dx in (-.03, .03): v += [(r * c - dx * s, r * s + dx * c, z + h) for r, h in q]
        link("fin", v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], rd)
    w = cyl(.13, -.06, .02, mat((.05, .2, .25), .1, coat=1, emit=(1, .6, .25), es=1.5), seg=40); w.rotation_euler = (math.pi / 2, 0, 0); w.location = (0, -.375, z + 1.45); tube([(.15 * math.cos(a), -.40, z + 1.45 + .15 * math.sin(a)) for a in np.linspace(0, 6.283, 40)], .025, br, True)
    f, m, lick = flame(.15, 4.5, down=True); p = point((0, -.4, -.5), 180, r=.3); point((0, -.8, -2.6), 160, r=.6)
    sm = _puff(); rnd = random.Random(5); pf = []
    for i in range(420): pf.append((ball(1, (0, 0, 0), sm, seg=28), rnd.uniform(-1, 1), rnd.uniform(-1, 1), i / 420, rnd.uniform(.6, 1.35)))
    stars(3000, 330, -6.75, 6.75, 18, -1.0, k=1.6)
    area((-8, -4, 5), (0, 0, 1), 620, 3); area((6, 4, 0), (0, 0, 1), 260, 2); sky((.014, .036, .052), (.004, .012, .022), .3)
    def anim(t):
        lick(t, 1.4)
        for o, a, b, q, s in pf:
            d = ((q + t * .95) % 1.0) * 8.0; r = (.10 + .62 * (d / 8) ** .7 * 1.5) * s; sp = .05 + 1.35 * (d / 8) ** 1.1
            o.location = (a * sp, b * sp * .6 + .1, -HH - .25 - d); o.scale = (r, r, r)
        p.data.energy = 180 * (1 + .1 * math.sin(50 * t)); cam.at(CX + .2 * t, -1.0)
    return anim

def float_():
    cam = Cam(D=13, h=1.3, blur=.25); zw = -1.45; us = np.linspace(-1, 1, 260); us = np.sign(us) * np.abs(us) ** 1.6 * 16; vs = np.concatenate([np.linspace(-9, 5, 200), np.linspace(5.3, 60, 60)])
    w = mat((.003, .014, .02), .05, spec=.6)
    U, V = np.meshgrid(us, vs); r = np.hypot(U, V)
    def hgt(t):
        t2 = t - .52; h = .05 * np.sin(1.3 * V + .7 * U + 2 * t) + .035 * np.sin(2.1 * U - 1.7 * V + 2.6 * t) + .022 * np.sin(3.9 * V + 1.1 * U - 3 * t) + .05 * (fbm(U * .9 + t * .4, V * 1.5, 3, 3) - .45); h = h * .55
        h = h + .035 * np.exp(-r * .7) * np.cos(7 * r - 9 * t)
        if t2 > 0: h = h - .30 * np.exp(-(r / .45) ** 2) * math.exp(-t2 * 6) + .16 * np.exp(-((r - 6.5 * t2) / .5) ** 2) * np.cos(9 * (r - 6.5 * t2)) * math.exp(-t2 * 1.6)
        return h
    g = grid(lambda a, b: (a, b, zw + 0 * a), us, vs, w); far = link("f", [(-900, 60, zw), (900, 60, zw), (900, 900, zw), (-900, 900, zw)], [(0, 1, 2, 3)], w); P = np.array([v.co for v in g.data.vertices]); 
    grp = bpy.data.objects.new("fl", None); C.scene.collection.objects.link(grp); wh = mat((.85, .80, .7), .3, coat=.5); rd = mat((.55, .05, .025), .3, coat=.5)
    a = lathe([(.001, -2.2), (.03, -2.1), (.16, -1.75), (.25, -1.35)], wh, 40); b = lathe([(.25, -1.35), (.24, -1.15), (.13, -.88), (HW, -HH)], rd, 40); o, m = bar(k=9); tip = lathe([(HW * .98, -HH), (HW * .98, HH)], emis(WARM, 9), 24); tip.location.y = .08
    p = point((0, -.3, 0), 30, r=.2)
    for q in (a, b, o, tip, p): q.parent = grp
    reed = mat((.012, .03, .03), .8); rnd = random.Random(8)
    for i in range(46):
        x = rnd.choice([rnd.uniform(-7.5, -4.6), rnd.uniform(3.2, 5.6)]); y = rnd.uniform(2, 7); h = rnd.uniform(2.2, 6); k = rnd.uniform(-.25, .25); tube([(x, y, zw - .2), (x + k * .2, y, zw + h * .5), (x + k * h * .5, y, zw + h)], .025, reed)
        if rnd.random() < .3: ball(.09, (x + k * h * .5, y, zw + h), reed, (1, 1, 3.5), 16)
    ball(26, (-150, 900, 122), emis((.62, .80, 1), .45, False)); area((-5, 14, 7), (0, 3, -1), 700, 3, gl=False); area((-6, -5, 6), (0, 0, -1), 200, 3); stars(3000, 160, 2.4, 6.75, 13, 1.3, k=1.6); sky((.014, .040, .055), (.004, .013, .021), .3)
    link("hill", [(-900, 800, zw)] + [(x, 800, zw + 14 + 30 * float(fbm(x * .008 + 4, 0, 5))) for x in range(-900, 901, 12)] + [(900, 800, zw)], [tuple(range(153))], mat((.004, .009, .012), 1))
    def anim(t):
        h = hgt(t); P[:, 2] = zw + h.ravel(); g.data.vertices.foreach_set("co", P.ravel()); g.data.update(); d = max(0, (t - .47) / .17); grp.location.z = -3.2 * min(1, d * d); grp.hide_render = False
        p.data.energy = 30 * (1 - min(1, d) ** 2); cam.at(CX + .2 * t, 1.3)
        for q in (a, b, o, tip): q.hide_render = d >= 1
    return anim

def honey():
    cam = Cam(D=14, h=2.6, blur=.6); wd = mat((.50, .20, .075), .4, bump=.3, bscale=4, stretch=(6, 6, .6), var=.3, coat=.3)
    pr = [(.001, HH + .06)]
    for i in range(7):
        z = HH + .12 + i * .30; r = (.52, .74, .84, .86, .80, .66, .46)[i]; pr += [(r - .05, z), (r, z + .03), (r, z + .15), (r - .05, z + .18), (r * .55, z + .20), (r * .55, z + .28)]
    pr += [(.17, HH + 2.3), (.13, 3.6), (.16, 9)]; lathe(pr, wd, 72)
    hm = mat((.95, .42, .06), .08, coat=1, emit=(1, .42, .08), es=.55); e = mat((1, .55, .15), .1, coat=.6, emit=(1, .56, .20), es=5)
    lathe([(.09, -HH - .02), (HW, -HH + .05), (.055, 0), (.06, .5), (HW, HH)], e, 32); lathe([(HW, HH - .02), (.22, HH + .10), (.55, HH + .30), (.70, HH + .5), (.60, HH + .62)], hm, 48)
    z = -HH - .10; lathe([(.001, z + .12), (.10, z + .11), (.2, z + .055), (.36, z + .05), (.44, z + .012), (.9, z), (2.45, z)], hm, 96)
    cer = mat((.03, .14, .15), .18, coat=.7, bump=.05); lathe([(2.45, z - .1), (2.60, z + .55), (2.68, z + .60), (2.78, z + .55), (2.5, z - .9), (1.5, z - 1.75), (1.2, z - 1.85)], cer, 120)
    box(-16, 14, -9, 8, z - 2.2, z - 1.85, mat((.075, .036, .024), .4, bump=.4, bscale=3, stretch=(.4, 5, 1), var=.4)); box(-20, 20, 9, 9.2, -8, 14, mat((.035, .075, .11), .9, var=.3, bscale=.5))
    point((0, -.5, 0), 26, r=.2); area((4.5, 5, 4), (0, 0, 0), 330, 2, (1, .55, .24)); area((-7, -4, 6), (0, 0, 0), 460, 3)
    return lambda t: cam.at(CX + .3 * t, 2.6)

def rain():
    cam = Cam(D=14, h=0, blur=1.25); rnd = random.Random(21); water = _drop()
    cols = [(1, .5, .18), (1, .62, .3), (.2, .6, .8), (.12, .42, .6), (1, .26, .1), (.3, .75, .7)]
    for i in range(70):
        y = rnd.uniform(24, 60); s = (y + 14) / 14; x = CX + (rnd.uniform(-6.5, 3.2)) * s; z = rnd.triangular(-5.5, 3.5, -1.5) * s; q = rnd.uniform(.10, .30) * s * .5; quads([(x, y, z, q, q)], emis(rnd.choice(cols), rnd.uniform(1.2, 5), False))
    for i in range(620):
        x, z = rnd.uniform(-6.9, 3.7), rnd.uniform(-6.6, 6.6); r = .025 + .16 * rnd.random() ** 3.2
        if abs(x) < .16 + r and -1.0 < z < 4.4: continue
        ball(r, (x, 0, z), water, (1, .42, rnd.uniform(1, 1.3)), 20)
    tr = []
    for x, z, L in ((-3.1, 1.2, 1.3), (-5.2, -1.4, 1.7), (2.2, -2.6, 1.2), (-1.7, -3.4, 1.0)): tr.append((lathe([(max(1e-6, .10 * (math.sin(math.pi * min(1, (u + .001) ** .42)) ** .7 * (1 - .55 * u)) if u < 1 else 0), z + L * u) for u in np.linspace(0, 1, 24)], water, 24, (x, 0, 0)), rnd.uniform(.6, 1.6))); tr[-1][0].scale = (1, .45, 1)
    e = mat((1, .7, .4), .05, coat=1, emit=WARM, es=5.5); u = np.linspace(0, 1, 40); o = lathe([(max(1e-6, (.115 * math.sin(math.pi * min(1, a / .21)) ** .6 if a < .105 else .052 + .063 * math.exp(-((a - .105) / .10) ** 2)) * (min(1, (1 - a) / .03) ** .5)), -HH + 2 * HH * a) for a in u], e, 32); o.scale = (1, .6, 1)
    for i in range(12): ball(rnd.uniform(.022, .045), (rnd.uniform(-.02, .02), 0, .86 + i * .28 + rnd.uniform(-.05, .05)), water, (1, .5, 1.5), 16)
    fr = mat((.02, .035, .04), .5, bump=.2); box(2.75, 3.15, -.5, .2, -7, 7, fr, .05); box(-8, 5, -.9, .2, -6.9, -5.55, fr, .06); box(-8, 5, -.4, .2, 5.2, 5.5, fr, .05)
    point((.3, -.5, 0), 8, r=.2); area((-6, -6, 6), (0, 0, 0), 120, 3); ambient((.005, .017, .026), 1)
    def anim(t):
        for q, v in tr: q.location.z = -v * t
        cam.at(CX + .3 * t, 0)
    return anim

def _drop():
    """a drop on a window: dark on top, the town upside down at the bottom, clear in the middle"""
    m, nt, o = __import__("rig")._nt("drop"); n = nt.nodes; l = nt.links; g = n.new("ShaderNodeNewGeometry"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(g.outputs["Normal"], sp.inputs[0]); r = n.new("ShaderNodeValToRGB"); mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; l.new(sp.outputs[2], mr.inputs[0]); l.new(mr.outputs[0], r.inputs[0])
    c = r.color_ramp; c.elements[0].position = .05; c.elements[0].color = (.95, .55, .26, 1); c.elements[1].position = .95; c.elements[1].color = (.0, .004, .006, 1); e = c.elements.new(.30); e.color = (.16, .42, .50, 1); e = c.elements.new(.55); e.color = (.02, .07, .10, 1)
    em = n.new("ShaderNodeEmission"); em.inputs[1].default_value = .75; l.new(r.outputs[0], em.inputs[0]); t = n.new("ShaderNodeBsdfTransparent"); lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; a = n.new("ShaderNodeMapRange"); a.inputs[1].default_value = .02; a.inputs[2].default_value = .55; a.inputs[3].default_value = .25; l.new(lw.outputs["Facing"], a.inputs[0]); x = n.new("ShaderNodeMixShader"); l.new(a.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(em.outputs[0], x.inputs[2])
    gl = n.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .05; ad = n.new("ShaderNodeMixShader"); ad.inputs[0].default_value = .06; l.new(x.outputs[0], ad.inputs[1]); l.new(gl.outputs[0], ad.inputs[2]); l.new(ad.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m

def tent():
    cam = Cam(D=30, h=.45, blur=.03); sn = mat((.42, .52, .60), .75, sss=.0, bump=.5, bscale=1.2); z0 = -HH - .03
    def gr(U, V): return U, V, z0 + .9 * (fbm(U * .16 + 3, V * .16 + 1, 2) - .47) * np.clip(np.hypot(U, V + 1) / 5 - .35, 0, 1) - .02
    vs = np.concatenate([np.linspace(-29.2, 8, 230), np.linspace(8.5, 90, 60)]); grid(gr, np.linspace(-26, 20, 260), vs, sn)
    m, nt, o = __import__("rig")._nt("fab"); n = nt.nodes; l = nt.links; p = n.new("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = (.24, .10, .035, 1); p.inputs["Roughness"].default_value = .85; tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sp.inputs[0]); r = n.new("ShaderNodeValToRGB"); mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.8; mr.inputs[2].default_value = .95; l.new(sp.outputs[2], mr.inputs[0]); l.new(mr.outputs[0], r.inputs[0]); r.color_ramp.elements[0].color = (1, .33, .08, 1); r.color_ramp.elements[1].color = (.18, .04, .01, 1); l.new(r.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .55; l.new(p.outputs[0], o.inputs[0])
    a, zt, D = 1.12, .98, 2.6
    link("tent", [(-a, 0, z0), (0, -.02, zt), (a, 0, z0), (-a, D, z0), (0, D, zt), (a, D, z0)], [(0, 1, 4, 3), (2, 1, 4, 5)], m)
    link("flap", [(-a, 0, z0), (-HW, 0, -HH), (-HW, 0, HH), (0, -.02, zt), (a, 0, z0), (HW, 0, -HH), (HW, 0, HH)], [(0, 1, 2, 3), (4, 5, 6, 3)], m); link("top", [(-HW, 0, HH), (HW, 0, HH), (0, -.02, zt)], [(0, 1, 2)], m)
    bar(k=8, y=.01); rp = mat((.3, .3, .3), .6); po = mat((.10, .06, .04), .6); tube([(0, -.03, zt - .02), (0, -.03, zt + .16)], .025, po)
    for q in ((-1.9, -.5), (1.9, -.5)): tube([(0, -.02, zt), (q[0], q[1], z0)], .008, rp)
    rnd = random.Random(3); st = mat((.10, .16, .22), 1)
    for i in range(16): y = -.9 - i * .85; x = .1 + .9 * math.sin(i * .32) + (.13 if i % 2 else -.13); b = ball(.1, (x, y, float(gr(np.array([x]), np.array([y]))[2][0]) + .004), st, (.9, 1.7, .06), 20)
    it = []
    for i in range(70): x = rnd.choice([rnd.uniform(-17, -3.2), rnd.uniform(3, 11)]); y = rnd.uniform(3, 24); it.append((x, y, float(gr(np.array([x]), np.array([y]))[2][0]) - .1, rnd.uniform(1.8, 4.2)))
    pines(it, mat((.018, .04, .045), .9)); mt = mat((.10, .16, .21), .9, bump=.8, bscale=.12, detail=9)
    grid(lambda U, V: (U, 160 + V * 60, -6 + V * 44 * np.clip(.15 + 1.1 * fbm(U * .018 + 9, V * .8, 6, 6), 0, 2)), np.linspace(-150, 120, 260), np.linspace(0, 1, 50), mt, False)
    point((0, -.7, -.2), 34, r=.3); point((0, 1.2, 0), 60, r=.3); sun((.5, .75, -.55), .16, (.45, .7, 1)); stars(3000, 380, 2.2, 6.75, 30, .45, k=1.5); sky((.018, .055, .075), (.004, .013, .022), .24)
    return lambda t: cam.at(CX + .5 * t, .45)

def road():
    H = 4.14; h = 3.4; D = 16; cam = Cam(D=D, x=0, h=h, blur=.03); zr = h - H; asp = mat((.035, .04, .043), .62, bump=1.0, bscale=26, detail=4, var=.4)
    link("road", [(-3.4, -16, zr), (3.4, -16, zr), (3.4, 900, zr), (-3.4, 900, zr)], [(0, 1, 2, 3)], asp); gr = mat((.022, .038, .032), .95, bump=1.4, bscale=3, var=.4)
    for a, b in ((-300, -3.4), (3.4, 300)): link("g", [(a, -16, zr - .03), (b, -16, zr - .03), (b, 900, zr - .03), (a, 900, zr - .03)], [(0, 1, 2, 3)], gr)
    def dash(y0, m, f=1.0, hero=False):
        y1 = y0 + 8.9; w0 = HW * (y0 + D) / D if hero else HW; w1 = HW * (y1 + D) / D if hero else HW * 1.35
        if not hero: w0 *= 1.0
        link("d", [(-w0, y0, zr + .004), (w0, y0, zr + .004), (w1, y1, zr + .004), (-w1, y1, zr + .004)], [(0, 1, 2, 3)], m)
    far = H * D / (h - HH) - D; L = far; pt = mat((.62, .58, .48), .6, bump=.5, bscale=20)
    link("hero", [(-HW, 0, zr + .004), (HW, 0, zr + .004), (HW * (far + D) / D, far, zr + .004), (-HW * (far + D) / D, far, zr + .004)], [(0, 1, 2, 3)], emis(WARM, 4.5))
    for i in (-1, 1, 2, 3, 4, 5, 6): dash(i * 20.5, pt)
    for sx in (-1, 1): link("e", [(sx * 3.02, -16, zr + .004), (sx * 3.14, -16, zr + .004), (sx * 3.14, 400, zr + .004), (sx * 3.02, 400, zr + .004)], [(0, 1, 2, 3)], pt)
    wh = mat((.16, .16, .15), .7); rf = emis((1, .45, .13), 2.2, False)
    for i in range(7):
        for sx in (-1, 1):
            if i == 0 and sx < 0: continue
            y = -2 + i * 15; box(sx * 4.1 - .07, sx * 4.1 + .07, y, y + .08, zr, zr + 1.25, wh, .02); quads([(sx * 4.1, y - .02, zr + .98, .035, .09)], rf)
    rnd = random.Random(6); it = [(rnd.choice([-1, 1]) * rnd.uniform(7.5, 26), rnd.uniform(4, 120), zr - .1, rnd.uniform(6, 13)) for i in range(170)]; pines(it, mat((.016, .034, .032), .95))
    for sx in (-1, 1): spot((sx * .9, -17, zr + 1.0), (sx * .7, 14, zr), 9500, 1.05, (1, .74, .44), .1, .9)
    stars(3000, 260, 3.6, 6.75, 16, h, 0, k=1.6); sun((-.3, .5, -.6), .06); sky((.018, .050, .068), (.004, .013, .022), .2)
    return lambda t: cam.at(0, h + .0 * t)

def bulb():
    cam = Cam(D=14, h=-.5, blur=.7); g = glass((1, .97, .92), .01, 1.5, .02); br = mat((.72, .46, .18), .25, 1); bk = mat((.02, .02, .02), .5)
    def one(x, y, z, lit):
        pr = [(.001, -2.05), (.5, -1.98), (1.0, -1.66), (1.32, -1.1), (1.38, -.55), (1.22, .15), (.85, .9), (.58, 1.45), (.50, 1.8)]
        from itertools import pairwise
        P = np.array(pr); s = np.linspace(0, len(P) - 1, 60); q = [(max(1e-6, float(np.interp(a, range(len(P)), np.convolve(np.pad(P[:, 0], 1, 'edge'), [.0, 1, .0], 'valid')))), float(np.interp(a, range(len(P)), P[:, 1]))) for a in s]
        for _ in range(3): q = [q[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(q, q[1:], q[2:])] + [q[-1]]
        o = [lathe(q, g, 80, (x, y, z))]
        th = []
        for i in range(60): th.append((.50 + .045 * math.sin(i * .63 * 2), 1.78 + i * .014))
        o += [lathe(th + [(.40, 2.68), (.30, 2.85)], br, 48, (x, y, z)), cyl(.36, 2.8, 3.5, bk, (x, y, z), b=.06), cyl(.045, 3.4, 12, bk, (x, y, z))]
        o.append(lathe([(.30, 1.78), (.16, 1.4), (.10, .92), (.001, .88)], glass((.95, 1, 1), .05, 1.5, .03), 32, (x, y, z)))
        for sx, zz in ((-1, -HH - .03), (1, HH + .02)): tube([(x + sx * .07, y, z + 1.0), (x + sx * .22, y, z + .86)] + ([(x + .02, y, z + HH + .02)] if sx > 0 else [(x - .30, y, z + .4), (x - .30, y, z - .65), (x - .14, y, z - HH - .05), (x, y, z - HH - .02)]), .014, mat((.5, .5, .5), .3, 1))
        return o
    one(0, 0, 0, True); one(-3.9, 5, 1.6, False); one(3.6, 7, -1.2, False); one(-6.8, 9, -1.8, False)
    f = [(.045 * math.cos(a), .045 * math.sin(a), -HH + .02 + 2 * (HH - .02) * i / 900) for i, a in enumerate(np.linspace(0, 2 * math.pi * 26, 901))]; tube(f, .021, emis((1, .56, .2), 13)); lathe([(.045, -HH), (.045, HH)], emis((1, .5, .16), 3), 20)
    bw = mat((.20, .10, .07), .85, bump=.8, bscale=6, var=.4); rnd = random.Random(2)
    for r in range(34):
        for c in range(13): x = -14 + c * 2.1 + (1.05 if r % 2 else 0); z = -13.32 + r * .72; box(x, x + 2.02, 9 + rnd.uniform(0, .06), 9.6, z, z + .64, bw, .03)
    box(-20, 16, 9.3, 9.8, -14, 12, mat((.02, .03, .032), 1)); point((0, -.02, 0), 700, r=.3); area((-6, -5, 4), (0, 0, 0), 300, 2.5, sy=5); ambient((.004, .012, .018), 1)
    return lambda t: cam.at(CX + .4 * t, -.5)

def books():
    cam = Cam(D=14, h=.5, blur=.3); rnd = random.Random(17); cols = [(.03, .09, .09), (.12, .025, .02), (.03, .055, .075), (.16, .09, .03), (.05, .08, .04), (.10, .06, .05), (.02, .03, .035), (.18, .15, .11)]
    ms = [mat(c, .55, bump=.35, bscale=20, var=.2) for c in cols]; gold = mat((.8, .5, .18), .28, 1); wd = mat((.10, .052, .028), .4, bump=.4, bscale=2, stretch=(.5, 2, 6), var=.4, coat=.2); pg = mat((.5, .45, .35), .9)
    for zf in (-HH, -HH + 3.35, -HH - 3.35, -HH - 6.7, -HH + 6.7):
        box(-9, 6, -.25, 3, zf - .22, zf, wd, .03); x = -8.5
        if zf == -HH: xs = -HW
        while x < 5:
            w = rnd.uniform(.17, .52); 
            if zf == -HH and x < HW + .01 and x + w > -HW - .01:
                w = -HW - .012 - x
                if w > .08: _book(x, w, rnd.uniform(1.8, 2.5), zf, rnd, ms, gold)
                x = HW + .012; continue
            if rnd.random() < .05 and abs(x) > 1.2: x += rnd.uniform(.3, .8); continue
            _book(x, w - .012, rnd.uniform(1.75, 2.85), zf, rnd, ms, gold); x += w
    box(-9, 6, 2.6, 3, -12, 12, wd); box(-HW, HW, .004, 1.6, -HH, HH, emis(WARM, .7), .0); bar(k=5.5); point((0, -.55, .1), 26, r=.15); area((-6, -8, 6), (-1, 0, 0), 560, 3); ambient((.004, .012, .018), 1)
    return lambda t: cam.at(CX + .4 * t, .5)
def _book(x, w, h, zf, rnd, ms, gold):
    y = rnd.uniform(-.05, .22); box(x, x + w, y, y + 1.7, zf, zf + h, rnd.choice(ms), min(.05, w * .25))
    if w > .2 and rnd.random() < .75:
        for f in rnd.choice([(.12, .15, .82), (.1, .9), (.2, .5, .8), (.86, .9)]): box(x + .012, x + w - .012, y - .006, y + .1, zf + h * f, zf + h * f + .028, gold)

def cat():
    cam = Cam(D=15, h=0, blur=.35); hx = -1.62; fur = mat((.006, .008, .010), .75, sheen=.4); ex = 1.62; R = .98
    ball(1, (hx, 2.6, -.35), fur, (3.7, 2.5, 3.1), 64); ball(1, (hx, .55, -1.85), fur, (1.25, 1.0, .82), 48)
    ball(1, (hx, 4.2, -6.0), fur, (3.6, 2.6, 4.6), 64)
    for s in (-1, 1):
        a, b, c, d = [np.array(q) for q in ((hx + s * .95, 2.0, 1.9), (hx + s * 3.25, 2.5, .9), (hx + s * 2.65, 2.3, 4.05), (hx + s * 2.2, 3.4, 1.5))]
        def ear(U, V):
            k = (1 - V) ** .62; q = (a[:, None, None] * (1 - U) + b[:, None, None] * U) * k + c[:, None, None] * (1 - k); q[1] += .55 * np.sin(np.pi * U) * k; q[0] += s * .22 * np.sin(np.pi * V) * (U - .35); return q[0], q[1], q[2]
        grid(ear, np.linspace(0, 1, 24), np.linspace(0, 1, 24), mat((.05, .028, .026), .8)); 
    ns = ball(.30, (hx, -.42, -1.62), mat((.10, .035, .03), .35, coat=.4), (1.1, .5, .75))
    m, nt, o = __import__("rig")._nt("iris"); n = nt.nodes; l = nt.links; tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"], sp.inputs[0])
    def M(op, a, b=None, cl=False):
        q = n.new("ShaderNodeMath"); q.operation = op; q.use_clamp = cl
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: l.new(v, q.inputs[i])
        return q.outputs[0]
    X, Z = sp.outputs[0], sp.outputs[2]; r = M('SQRT', M('ADD', M('MULTIPLY', X, X), M('MULTIPLY', Z, Z))); an = M('ARCTAN2', Z, X)
    cb = n.new("ShaderNodeCombineXYZ"); l.new(M('MULTIPLY', an, 9.0), cb.inputs[0]); l.new(M('MULTIPLY', r, 1.6), cb.inputs[1]); t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1.6; t.inputs["Detail"].default_value = 5; l.new(cb.outputs[0], t.inputs["Vector"])
    cr = n.new("ShaderNodeValToRGB"); l.new(M('ADD', M('MULTIPLY', r, .85), M('MULTIPLY', M('SUBTRACT', t.outputs[0], .5), .75)), cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = .06; e[0].color = (.42, .22, .02, 1); e[1].position = .92; e[1].color = (.004, .02, .015, 1); q = e.new(.40); q.color = (.12, .24, .05, 1); q = e.new(.72); q.color = (.02, .13, .08, 1)
    p = n.new("ShaderNodeBsdfPrincipled"); p.inputs["Roughness"].default_value = .25; p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = .02; l.new(cr.outputs[0], p.inputs["Base Color"]); l.new(cr.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .55; l.new(p.outputs[0], o.inputs[0])
    lids = []; lidm = mat((.004, .005, .006), .95, spec=.1); e = emis(WARM, 6)
    for x in (0, 2 * hx):
        ball(R, (x, R + .01, 0), m, seg=72)
        # pupil: a narrow leaf with the height of the bar, just in front of the eye
        k = 24; v = []; 
        for i in range(k + 1): u = -1 + 2 * i / k; w = HW * (1 - abs(u) ** 5) ** .5; v += [(x - w, -.0, HH * u), (x + w, -.0, HH * u)]
        def yb(vx, vz): return R + .01 - math.sqrt(max(0, R * R - (vx - x) ** 2 - vz * vz)) - .012
        v = [(a, yb(a, c), c) for a, b, c in v]; link("pupil", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)], e)
        for s in (1, -1):
            pr = [(max(1e-6, (R + .05) * math.sin(a)), (R + .05) * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)]; q = lathe(pr, lidm, 64, (x, R + .01, 0)); q["s"] = s; lids.append(q)
    wk = mat((.35, .38, .4), .4); rnd = random.Random(1)
    for s in (-1, 1):
        for i in range(6): a = -.12 + i * .07; A_, B_, D_ = [np.array(q) for q in ((hx + s * .8, -.35, -1.95 + a), (hx + s * 2.5, -.95, -1.62 + a * 3.2), (hx + s * 4.2, -.5, -2.45 + a * 6))]; tube([tuple(A_ * (1 - u) ** 2 + 2 * B_ * u * (1 - u) + D_ * u * u) for u in np.linspace(0, 1, 24)], .007, wk)
    _fur(hx, rnd); point((.0, -.9, 0), 9, r=.2); point((2 * hx, -.9, 0), 9, r=.2); area((-7, 5, 6), (hx, 2, 1), 1500, 3); area((5, 5, 5), (hx, 2, 1), 1100, 2.5); area((-3, -9, 7), (hx, 0, 0), 110, 1.2); ambient((.0022, .0080, .0125), 1)
    def anim(t):
        b = math.exp(-((t - .52) / .062) ** 2); b = min(1, b * 1.35)
        for q in lids:
            s = q["s"]; op = math.radians(56 if s > 0 else 50) * (1 - b) + math.radians(-6 if s > 0 else 2) * b
            q.rotation_euler = ((-op if s > 0 else math.pi + op) , 0, 0)
        cam.at(CX + .25 * t, 0)
    return anim
def _fur(hx, rnd):
    r = np.random.default_rng(3); n = 42000; d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = d[d[:, 1] < .55]
    c = np.array([hx, 2.6, -.35]); s = np.array([3.7, 2.5, 3.1]); P = c + d * s; N = d / s; N /= np.linalg.norm(N, axis=1)[:, None]
    ok = np.ones(len(P), bool)
    for x in (0, 2 * hx): ok &= np.hypot(P[:, 0] - x, P[:, 2]) > 1.0
    P, N = P[ok], N[ok]; m = len(P); out = np.stack([P[:, 0] - hx, 0 * P[:, 0], P[:, 2] + .6], -1); out /= np.linalg.norm(out, axis=1)[:, None] + 1e-6; T = out - (out * N).sum(1)[:, None] * N; L = (.32 * r.uniform(.6, 1.2, m))[:, None]
    E = []; EN = []; ET = []
    k = 30000; q = r.normal(size=(k, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q = q[(q[:, 1] < .55) & (q[:, 2] > -.35)]; k = len(q); sb = np.array([3.6, 2.6, 4.6]); nb = q / sb; nb /= np.linalg.norm(nb, axis=1)[:, None]; dn = np.tile(np.array([0, 0, -1.]), (k, 1)); dn = dn - (dn * nb).sum(1)[:, None] * nb
    E.append(np.array([hx, 4.2, -6.0]) + q * sb); EN.append(nb); ET.append(dn * 1.1)
    for s in (-1, 1):
        a, b, c = [np.array(q) for q in ((hx + s * .95, 2.0, 1.9), (hx + s * 3.25, 2.5, .9), (hx + s * 2.65, 2.3, 4.05))]; k = 5200; v = r.random(k); u = r.random(k); edge = r.random(k) < .6; u = np.where(edge, np.round(u) + r.normal(size=k) * .02, u); q = (1 - v) ** .62
        pt = (a * (1 - u[:, None]) + b * u[:, None]) * q[:, None] + c * (1 - q[:, None]); pt[:, 1] += .55 * np.sin(np.pi * np.clip(u, 0, 1)) * q + np.where(edge, 0, .06); pt[:, 0] += s * .22 * np.sin(np.pi * v) * (u - .35); up = (c - (a + b) / 2); up = up / np.linalg.norm(up); out_ = np.sign(u - .5)[:, None] * (b - a) / np.linalg.norm(b - a)
        E.append(pt); EN.append(np.tile(np.array([0, -.25, 0.]), (k, 1)) + out_ * .35); ET.append(np.tile(up, (k, 1)) * .8)
    P = np.concatenate([P] + E); N = np.concatenate([N] + EN); T = np.concatenate([T] + ET); m = len(P); L = np.concatenate([L, .26 * r.uniform(.6, 1.2, (m - len(L), 1))])
    A = P; B = P + (N * .45 + T * .6) * L * .55; D = P + (N * .55 + T * 1.25 + r.normal(size=(m, 3)) * .12) * L
    cu = bpy.data.hair_curves.new("fur"); cu.add_curves([3] * m); cu.position_data.foreach_set("vector", np.stack([A, B, D], 1).astype(np.float32).ravel())
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", 'FLOAT', 'POINT'); ra.data.foreach_set("value", np.tile(np.array([.009, .007, .001], np.float32), m))
    cu.materials.append(mat((.010, .013, .016), .45, spec=.6)); o = bpy.data.objects.new("fur", cu); C.scene.collection.objects.link(o)

def ufo():
    cam = Cam(D=40, h=.55, blur=.04); rnd = random.Random(31); z0 = -HH - .02
    def gr(U, V): return U, V, z0 + .55 * (fbm(U * .10 + 2, V * .08, 4) - .46) * np.clip(np.hypot(U, V * .6) / 4 - .3, 0, 1)
    grid(gr, np.linspace(-34, 30, 260), np.concatenate([np.linspace(-34, 10, 200), np.linspace(11, 160, 70)]), mat((.050, .085, .052), .95, bump=2.0, bscale=9, stretch=(1, .35, 1), var=.4))
    hull = mat((.42, .47, .50), .22, 1); lathe([(.001, HH), (.16, HH), (.34, HH + .05), (.78, HH + .20), (.84, HH + .245), (.78, HH + .29), (.42, HH + .40), (.34, HH + .41)], hull, 96)
    lathe([(.34, HH + .40), (.32, HH + .52), (.24, HH + .64), (.12, HH + .70), (.001, HH + .715)], mat((.03, .16, .18), .08, coat=1, emit=(.25, .8, .85), es=.35), 64); e = emis((1, .6, .28), 5, False)
    lamps = [ball(.026, (.72 * math.cos(a), .72 * math.sin(a), HH + .165), e, seg=12) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]; cyl(.10, HH + .002, HH + .03, hull, seg=32)
    o, m = bar(k=6.5); s = spot((0, 0, HH + .1), (0, 0, z0), 900, .75, r=.08, blend=.8); point((0, -.9, -.2), 26, r=.3)
    def cow(x, y, k, f, look):
        g = float(gr(np.array([x]), np.array([y]))[2][0]); wh = mat((.72, .68, .62), .8); bk = mat((.02, .018, .018), .8); u = lambda dx, dz, r, sc, m, dy=0: ball(r * k, (x + f * dx * k, y + dy * k, g + dz * k), m, sc, 20)
        u(0, .30, .17, (1.45, .85, .9), wh); u(-.10, .34, .10, (1.2, 1.55, 1.1), bk); u(.12, .27, .07, (1.1, 2.1, 1.0), bk); u(.27, .40 + .05 * look, .09, (1, .8, 1), wh); u(.37, .43 + .10 * look, .075, (1.45, .8, .85), bk)
        for dx in (-.17, -.12, .13, .18): cyl(.02 * k, g, g + .24 * k, wh if dx > 0 else bk, (x + f * dx * k, y + (.05 if dx in (-.12, .18) else -.05) * k, 0), 10)
    cow(-.62, -.1, .92, 1, 1.0); cow(-3.3, 2.5, .95, 1, .3); cow(2.15, 1.2, .95, -1, .6); cow(-5.1, -3.0, 1.0, 1, 0)
    ps = mat((.06, .045, .035), .9); py = 3.4
    for i in range(16): x = -9 + i * 1.05; g = float(gr(np.array([x]), np.array([py]))[2][0]); box(x - .035, x + .035, py, py + .06, g - .1, g + .52, ps)
    for h_ in (.22, .42): tube([(x, py - .02, float(gr(np.array([x]), np.array([py]))[2][0]) + h_) for x in np.linspace(-9, 6.7, 60)], .018, ps)
    pines([(rnd.uniform(-34, 26), rnd.uniform(38, 60), -1.0, rnd.uniform(1.6, 4.4)) for i in range(150)], mat((.008, .020, .020), .95)); stars(3000, 330, 1.4, 6.75, 40, .55, k=1.6); area((-20, -14, 18), (0, 0, 0), 3800, 7); sky((.022, .064, .080), (.004, .013, .022), .19)
    def anim(t):
        for i, q in enumerate(lamps): q.scale = [1.5 if (i + int(t * 15)) % 3 == 0 else .7] * 3
        cam.at(CX + .5 * t, .55)
    return anim

def mic():
    cam = Cam(D=15, h=.9, blur=.45); zf = -HH - .07; fl = mat((.17, .085, .045), .30, bump=.35, bscale=3, stretch=(6, .4, 1), var=.35, coat=.2)
    for i in range(40): box(-11 + i * .52, -11 + i * .52 + .51, -6.5, 7, zf - .3, zf, fl, .006)
    box(-12, 12, -6.6, -6.5, -9, zf, mat((.02, .02, .022), .7)); cu = mat((.30, .022, .018), .85, sheen=.5, bump=.2, bscale=20)
    grid(lambda U, V: (U, 6 + .42 * np.sin(U * 3.4 + 1.2 * np.sin(U * .9)) + .12 * np.sin(U * 9 + 1), V), np.linspace(-14, 12, 700), np.linspace(zf, 13, 12), cu)
    st = mat((.55, .55, .56), .22, 1); bk = mat((.02, .021, .023), .35, coat=.3); lathe([(.001, zf + .085), (.10, zf + .085), (.14, zf + .07), (.46, zf + .045), (.50, zf + .02), (.50, zf)], bk, 80)
    lathe([(HW, -HH), (HW, HH)], emis(WARM, 5.2), 24); cyl(.085, HH, HH + .14, bk, seg=32, b=.015)
    a = math.radians(-32); g = bpy.data.objects.new("m", None); C.scene.collection.objects.link(g); q = [lathe([(.05, -.42), (.075, -.40), (.12, .24), (.13, .26)], bk, 40), lathe([(.13, .26), (.155, .28), (.155, .32), (.13, .34)], st, 40), ball(.20, (0, 0, .48), mat((.42, .42, .43), .35, 1, bump=3, bscale=34), (1, 1, 1.02), 48)]
    for o in q: o.parent = g
    g.scale = (1.35, 1.35, 1.35); g.location = (.03, 0, HH + .42); g.rotation_euler = (0, a, 0); seat = mat((.045, .012, .014), .8, sheen=.3)
    for r, y in enumerate((-9.3, -8.0)):
        k = (15 + y) / 15
        for i in range(9): x = CX + (-6.6 + i * 1.62 + .8 * r) * k; w = .68 * k; b = box(x - w, x + w, y, y + .2, -9, (-4.75 + .75 * r) * k + .9 * (1 - k), seat, .16)
    spot((1.2, -2.5, 13), (0, 0, zf), 9000, .26, (1, .72, .42), .15, .35); point((0, -.6, 0), 14, r=.2); area((-6, 3.5, 9), (-1, 6, 1), 260, 3); area((-1, -7.4, .5), (-1.4, -9.2, -4), 85, 2.5, gl=False); ambient((.003, .009, .014), 1)
    return lambda t: cam.at(CX + .3 * t, .9)

ALL = dict(door=door, match=match, candle=candle, smoke=smoke, lighthouse=lighthouse, hourglass=hourglass, clock=clock, piano=piano, record=record, thermo=thermo, rocket=rocket, float=float_, honey=honey, rain=rain, tent=tent, ufo=ufo, road=road, bulb=bulb, books=books, mic=mic, cat=cat)
