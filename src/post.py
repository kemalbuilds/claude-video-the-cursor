"""linear EXR to finished picture: glow, tone, colour, grain. Runs with Blender's own python (numpy + OpenImageIO)."""
import numpy as np, OpenImageIO as oi, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL

def load(p):
    i = oi.ImageInput.open(p); a = i.read_image(0, 0, 0, 3, "float"); s = i.spec(); a = np.asarray(a, np.float32).reshape(s.height, s.width, 3); i.close(); return np.nan_to_num(np.clip(a, 0, 400))
def save(p, a):
    a = np.ascontiguousarray(a); o = oi.ImageOutput.create(p); s = oi.ImageSpec(a.shape[1], a.shape[0], a.shape[2], "uint8"); s.attribute("CompressionQuality", 92); o.open(p, s); o.write_image(a); o.close()

def _down(a, k):
    h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, 3).mean((1, 3))
def _up(a, h, w):
    def ax(n, m): x = (np.arange(n) + .5) * m / n - .5; i = np.clip(np.floor(x).astype(int), 0, m - 1); j = np.clip(i + 1, 0, m - 1); return i, j, np.clip(x - i, 0, 1).astype(np.float32)
    i, j, f = ax(h, a.shape[0]); a = a[i] * (1 - f[:, None, None]) + a[j] * f[:, None, None]
    i, j, f = ax(w, a.shape[1]); return a[:, i] * (1 - f[None, :, None]) + a[:, j] * f[None, :, None]
def _gauss(a, s):
    r = int(3 * s) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); n = [a.shape[0] + 2 * r, a.shape[1] + 2 * r]
    ky = np.fft.rfft(k, n[0] + 1); f = np.fft.rfft(a, n[0] + 1, axis=0) * ky[:, None, None]; a = np.fft.irfft(f, n[0] + 1, axis=0)[r:r + a.shape[0]]
    kx = np.fft.rfft(k, n[1] + 1); f = np.fft.rfft(a, n[1] + 1, axis=1) * kx[None, :, None]; return np.fft.irfft(f, n[1] + 1, axis=1)[:, r:r + a.shape[1]].astype(np.float32)
def glow(a, amt=1.0):
    h, w = a.shape[:2]; q = w / 1080; b = a * np.minimum(1, 9.0 / np.maximum(a.max(-1, keepdims=True), 1e-6))
    if q > .4: d1 = _down(b, 2); d2 = _down(b, 8); g = .055 * _up(_gauss(d1, 5 * q / 2), h, w) + .040 * _up(_gauss(d2, 22 * q / 8), h, w) + .030 * _up(_gauss(d2, 80 * q / 8), h, w)
    else: d2 = _down(b, 2); g = .055 * _gauss(b, 5 * q) + .04 * _up(_gauss(d2, 22 * q / 2), h, w) + .03 * _up(_gauss(d2, 80 * q / 2), h, w)
    return a * (1 - .05 * amt) + g * amt

def tone(x):
    x = x * 0.92; a, b, c, d, e = 2.51, .03, 2.43, .59, .14; y = np.clip(x * (a * x + b) / (x * (c * x + d) + e), 0, 1)
    l = y @ np.array([.2126, .7152, .0722], np.float32); y = np.clip(y + (y - l[..., None]) * .06, 0, 1)
    y = np.where(y <= .0031308, 12.92 * y, 1.055 * np.power(np.maximum(y, 1e-8), 1 / 2.4) - .055)
    sh = (1 - np.clip(l * 3, 0, 1))[..., None]; return y + sh * np.array([-.004, .004, .010], np.float32) * np.clip(y * 8, 0, 1)

_V = {}
def vignette(h, w):
    if (h, w) not in _V: y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot((x - w * .56) / w, (y - h / 2) / h * 1.05); _V[(h, w)] = (1 - .55 * np.clip(r - .22, 0, 1) ** 1.5)[..., None]
    return _V[(h, w)]
def grain(h, w, f, amt=.013):
    r = np.random.default_rng(7000 + f % TL.N); n = r.normal(size=(h, w, 1)).astype(np.float32); c = r.normal(size=(h, w, 3)).astype(np.float32); n = .8 * n + .25 * c
    return amt * (n + np.roll(n, 1, 0) + np.roll(n, 1, 1) + np.roll(n, (1, 1), (0, 1))) / 2

def XZ(h, w):
    """units on the plane y=0 for every pixel"""
    q = 1080 / w; x = ((np.arange(w) + .5) * q - 700) / 100; z = (675 - (np.arange(h) + .5) * q) / 100; return np.meshgrid(x.astype(np.float32), z.astype(np.float32))

def add_smoke(a, t):
    X, Z = XZ(*a.shape[:2]); z = Z + .60; out = 0; top = 1.0 + 6.2 * min(1, t / 1.1) ** .8
    for i, (ph, am, wd) in enumerate(((0, 1, 1), (1.1, .8, .8), (2.4, .65, 1.4), (3.7, .5, 2.2))):
        u = np.clip(z, 0, None); sw = u ** 1.35 * .10; c = .02 + sw * np.sin(1.35 * u - 3.4 * t + ph) + sw * .55 * np.sin(2.7 * u - 5.1 * t + 2 * ph) + .02 * u * (i - 1.2)
        s = (.022 + .032 * u) * wd; out = out + am * np.exp(-((X - c) / s) ** 2) * .055 / (s + .05) * .5 * (1 + .5 * np.sin(5 * (X - c) / s * .6 + ph))
    out = out * np.clip(z / .12, 0, 1) * np.clip((top - z) / 1.6, 0, 1) * np.exp(-.16 * np.clip(z, 0, None)) * min(1, t / .07) * (1 - .35 * min(1, t / 1.5))
    return a + out[..., None] * np.array([.11, .19, .25], np.float32) * 1.25

def add_beam(a, t):
    X, Z = XZ(*a.shape[:2]); z = Z - .63; ang = 2.55 - 2.6 * t; out = 0
    for s in (0, math.pi):
        c = math.cos(ang + s); L = 9.5 * abs(c) + .4; d = X * (1 if c >= 0 else -1); w = .035 + .085 * np.clip(d, 0, None) / (abs(c) + .12)
        out = out + np.where(d > 0, np.exp(-(z / w) ** 2) * np.exp(-d / (L * .55)) * .05 / (w + .04), 0) * (.55 + .45 * (math.sin(ang + s) < 0) * 1)
    f = max(0, -math.sin(ang)) ** 40 + max(0, math.sin(ang)) ** 40; r2 = X * X + z * z
    return a + (out[..., None] + (f * .10 / (r2 + .02) * np.exp(-r2 / 4))[..., None]) * np.array([1, .72, .40], np.float32) * 1.5

def add_snow(a, t, seed, n=90, v=1.2, k=.10):
    h, w = a.shape[:2]; r = np.random.default_rng(seed); q = w / 1080
    for i in range(n):
        dp = r.uniform(0, 1); R = (1.6 + 9 * dp ** 3) * q; x = (r.uniform(-20, 1100) + 14 * math.sin(2 * t + i) + 18 * t) * q; y = ((r.uniform(0, 1400) + v * (60 + 140 * dp) * t) % 1400 - 25) * q
        x0, x1, y0, y1 = int(x - R - 2), int(x + R + 3), int(y - R - 2), int(y + R + 3)
        if x0 < 0 or y0 < 0 or x1 >= w or y1 >= h: continue
        Y, X = np.mgrid[y0:y1, x0:x1]; m = np.clip(R + .5 - np.hypot(X - x, Y - y), 0, 1); a[y0:y1, x0:x1] += (m * k * (1.4 - dp) / (1 + .02 * R * R))[..., None] * np.array([.65, .85, 1], np.float32)
    return a

def add_ufo(a, t):
    X, Z = XZ(*a.shape[:2]); u = np.clip((.74 - Z) / 1.48, 0, 1.02); w = .10 + .34 * u; m = np.exp(-(X / w) ** 4) * (Z < .74) * (Z > -.80) * (.55 + .45 * (1 - u))
    return a + (m * .085)[..., None] * np.array([1, .68, .36], np.float32)
def add_spot(a, t):
    X, Z = XZ(*a.shape[:2]); u = (Z + .8) / 13.8; c = 1.2 * u; w = .30 + 1.35 * (1 - u); m = np.exp(-((X - c) / w) ** 4) * (Z > -.82) * (.35 + .9 * np.clip(u, 0, 1))
    return a + (m * .10)[..., None] * np.array([1, .72, .44], np.float32)

def add_town(a, t):
    """the lighthouse of the film stands far out at the horizon"""
    k = np.clip((t * 30 - 140) / 40, 0, 1) * np.clip((318 - t * 30) / 30, 0, 1)
    f_ = round(t * 30)
    if f_ >= 330 and f_ % 30 < 16: a = add_halo(.55 * (.45 if f_ < 360 else 1) * (.67 if f_ % 30 in (0, 15) else 1), 0)(a, t)       # the one that stays
    if k <= 0: return a
    X, Z = XZ(*a.shape[:2]); x = X + 4.7; z = Z - 3.57; ph = math.sin(2 * math.pi * t / 4 + .6); f = max(0, ph) ** 24; w = .02 + .03 * np.abs(x)
    b = np.exp(-(z / w) ** 2) * np.exp(-np.abs(x) / (.25 + 1.6 * abs(math.cos(2 * math.pi * t / 4 + .6)))) * .06; r2 = x * x + z * z
    return a + ((b + (1.2 + 8 * f) * np.exp(-r2 / .0007) + f * .012 / (r2 + .02)) * k)[..., None] * np.array([1, .70, .40], np.float32)

def add_halo(k, z0=-.15):
    def f(a, t):
        X, Z = XZ(*a.shape[:2]); r2 = X * X + ((Z - z0) * .8) ** 2; return a + (k * (.16 * np.exp(-r2 / .16) + .055 * np.exp(-r2 / 1.3) + .016 * np.exp(-r2 / 9)))[..., None] * np.array([1, .50, .17], np.float32)
    return f

OVER = dict(match=lambda a, t: add_halo(.9 + 1.2 * math.exp(-t * 9))(a, t), candle=add_halo(1.0), town=add_town, smoke=add_smoke, lighthouse=add_beam, ufo=add_ufo, mic=add_spot, thermo=lambda a, t: add_snow(a, t, 5), tent=lambda a, t: add_snow(a, t, 8, 120, 1.0, .08))
EXPO = {}
def develop(a, n, t, f=0, env=1.0, g=.013):
    if n in OVER: a = OVER[n](a.copy(), t)
    a = a * EXPO.get(n, 1.0) * env; h, w = a.shape[:2]
    y = tone(glow(a) * vignette(h, w)); return y + grain(h, w, f, g) * (.35 + .65 * np.clip(y.mean(-1, keepdims=True) * 6, 0, 1))
def u8(y): return (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8)
