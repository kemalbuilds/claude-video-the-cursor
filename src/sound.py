"""All sound made here, numpy only. sound.py <out.wav>. Times come from timeline.py."""
import numpy as np, sys, os, wave, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as TL
SR = 48000; N = int(TL.N / TL.FPS * SR); mus = np.zeros((N + SR * 6, 2)); fx = np.zeros((N + SR * 6, 2)); rng = np.random.default_rng(12)
def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.normal(size=int(d * SR))
def filt(x, lo=None, hi=None, sl=2):
    """soft band filter in the frequency domain"""
    n = len(x) + SR // 4; f = np.fft.rfftfreq(n, 1 / SR) + 1e-3; X = np.fft.rfft(x, n); g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * sl))
    if lo: g /= np.sqrt(1 + (lo / f) ** (2 * sl))
    return np.fft.irfft(X * g, n)[:len(x)]
def ad(d, a, dec): t = T(d); return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / dec) * np.minimum(1, (d - t) / .02).clip(0)
def swell(d, a, r): t = T(d); return np.sin(np.pi / 2 * np.minimum(1, t / a)) ** 2 * np.sin(np.pi / 2 * np.minimum(1, (d - t) / r)) ** 2
def put(bus, x, f, g=1.0, pan=.1):
    i = int(round(f / TL.FPS * SR)); a = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    j = max(0, -i); x = x[j:]; i = max(0, i); k = min(len(x), len(bus) - i); bus[i:i + k, 0] += x[:k] * g * a[0]; bus[i:i + k, 1] += x[:k] * g * a[1]
def sine(f, d, vib=0): t = T(d); f = np.broadcast_to(f, t.shape); return np.sin(2 * np.pi * np.cumsum(f) / SR + vib)
def mid(m): return 440 * 2 ** ((m - 69) / 12)
def bell(m, d=1.6, dec=.5, parts=((1, 1), (2, .28), (3, .10), (4.02, .05))): return sum(a * sine(mid(m) * k, d) * ad(d, .004, dec / k ** .7) for k, a in parts)
def soft(m, d=1.8, dec=.7): return sum(a * sine(mid(m) * k * (1 + .0006 * k), d) * ad(d, .008, dec / k ** .8) for k, a in ((1, 1), (2, .35), (3, .16), (4, .06), (5, .03)))   # soft felt piano

S = {w[0]: w[1] for w in TL.WORLDS}; TW = TL.TOWN
def tick(g=1, m=81): return g * (sine(mid(m), .09) * ad(.09, .002, .018) + .5 * sine(mid(m - 12), .09) * ad(.09, .002, .025)) + g * .10 * filt(noise(.09), 500, 2200) * ad(.09, .002, .008)
# ---- cursor blinks
for f in range(TL.N):
    on = TL.cursor_on(f)
    if (f < TL.T0 or f >= TL.CUR) and on and (f == 0 or not TL.cursor_on(f - 1)):
        if f == 0: continue                                     # the loop: this tick was at the end of the film
        put(fx, tick(.23 if f < TL.T0 else .20), f)
# ---- worlds
def creak():
    d = 1.0; t = T(d); f = 95 + 38 * np.sin(2.2 * t + .4) + 14 * np.sin(9 * t); x = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in range(1, 9)); x *= .5 + .5 * np.sin(2 * np.pi * np.cumsum(11 + 9 * t) / SR) ** 2
    return filt(x, 220, 1300) * swell(d, .10, .55)
def whoosh(d, lo, hi, a=.05, r=None): return filt(noise(d), lo, hi) * swell(d, a, r or d - a)
def thud(f0=95, d=.5, dec=.12): t = T(d); return sine(f0 * (1 + .9 * np.exp(-t * 38)), d) * ad(d, .004, dec)
def drop(f0=520, f1=1250, d=.16): t = T(d); return sine(f0 + (f1 - f0) * (t / d) ** 1.6, d) * ad(d, .004, .055)
def wood(m=62, d=.25): return (sine(mid(m), d) + .5 * sine(mid(m) * 2.71, d) * np.exp(-T(d) * 40)) * ad(d, .002, .045)
put(fx, creak(), S["door"], .30); put(fx, thud(70, .7, .2), S["door"], .38); put(fx, whoosh(1.4, 120, 700, .02), S["door"], .10)
put(fx, whoosh(.24, 700, 2600, .03), S["match"], .20, .15); put(fx, whoosh(.8, 160, 900, .10), S["match"] + 3, .40, .15)
put(fx, whoosh(1.4, 90, 420, .15), S["candle"], .22); put(fx, thud(120, .25, .05), S["candle"], .18)
put(fx, whoosh(.46, 350, 1500, .22, .2), S["smoke"] - 11, .42, -.3); put(fx, whoosh(1.2, 200, 650, .02), S["smoke"], .07)
def horn(): d = 1.5; return filt(sum(sine(mid(38) * k, d) / k ** 1.2 for k in range(1, 7)), None, 420) * swell(d, .09, .9)
put(fx, horn(), S["lighthouse"], .29, .2); wv = filt(noise(1.9), 150, 900) * swell(1.9, .5, 1.1); put(fx, wv, S["lighthouse"], .16, -.3)
put(fx, filt(noise(1.0), 1400, 3600) * swell(1.0, .03, .3) * (1 + .25 * filt(rng.normal(size=SR), None, 14) * 8).clip(.3, 1.6), S["hourglass"], .125, .1)
for k in (0, 15): put(fx, wood(79 if k else 83, .18), S["clock"] + k, .26); put(fx, bell(96, .3, .04), S["clock"] + k, .05)
put(fx, soft(69, 2.2, .9), S["piano"], .34); put(fx, soft(57, 2.2, .9), S["piano"], .22)
put(fx, whoosh(.95, 180, 900, .02, .2), S["record"], .10); put(fx, thud(85, .4, .07), S["record"], .34)
put(fx, sine(mid(69) * (1 + .5 * np.clip((T(.95) - .5) / .3, 0, 1) ** 2), .95) * swell(.95, .04, .12) * (.4 + .6 * np.clip(T(.95) / .8, 0, 1)), S["thermo"], .12); put(fx, bell(81, .5, .12), S["thermo"], .10)
put(fx, whoosh(1.15, 40, 330, .03, .45), S["rocket"], .95); put(fx, whoosh(1.0, 300, 1300, .03, .5), S["rocket"], .13); put(fx, thud(52, .9, .3), S["rocket"], .5)
put(fx, drop(380, 640, .16), S["float"], .22); put(fx, drop(300, 880, .24), S["float"] + 15, .42); put(fx, whoosh(.6, 250, 1300, .02), S["float"] + 15, .16); put(fx, drop(700, 1200, .1), S["float"] + 21, .12, .3)
t = T(.42); put(fx, sine(210 + 60 * np.sin(17 * t), .42) * swell(.42, .05, .25), S["honey"], .20); put(fx, drop(230, 330, .2), S["honey"], .25)
for k, m in ((0, 86), (4, 81), (7, 88), (10, 83)): put(fx, drop(mid(m), mid(m) * 1.25, .08), S["rain"] + k, .13, rng.uniform(-.5, .5))
put(fx, whoosh(.4, 400, 2200, .05), S["rain"], .06)
put(fx, filt(noise(.5), 350, 1500) * swell(.5, .16, .30), S["tent"], .26); put(fx, thud(140, .25, .05), S["tent"], .20)
t = T(.5); put(fx, sine(520 + 90 * np.sin(2 * np.pi * 7 * t), .5) * swell(.5, .03, .2), S["ufo"], .13); put(fx, sine(260 + 45 * np.sin(2 * np.pi * 7 * t), .5) * swell(.5, .03, .2), S["ufo"], .13)
put(fx, thud(120, .3, .05), S["mic"], .50); put(fx, thud(120, .3, .05), S["mic"] + 9, .34); put(fx, sine(660, .8) * swell(.8, .45, .25), S["mic"] + 6, .022)
t = T(.6); put(fx, filt(sum(sine((92 - 14 * t) * k, .6) / k for k in range(1, 6)), None, 500) * swell(.6, .10, .35), S["road"], .22); put(fx, whoosh(.55, 200, 1100, .22, .3), S["road"], .22, -.2)
put(fx, bell(88, .6, .10, ((1, 1), (2.76, .3))), S["bulb"], .12); put(fx, filt(sum(sine(100 * k, .45) / k for k in (1, 2, 3, 4)), None, 500) * swell(.45, .02, .1), S["bulb"], .11); put(fx, wood(72, .12), S["bulb"], .25)
put(fx, thud(150, .22, .04), S["books"], .42); put(fx, whoosh(.3, 300, 1500, .02), S["books"], .12)
t = T(.9); put(fx, filt((.55 + .45 * np.sin(2 * np.pi * 25 * t)) * sum(sine(54 * k, .9) / k ** .8 for k in range(1, 8)), 60, 520) * swell(.9, .08, .3), S["cat"], .30); put(fx, drop(520, 420, .10), S["cat"] + 15, .16)
put(fx, thud(60, .8, .25), TW, .36)
# ---- the town: every window that joins is a small soft tick, then they find one beat
for f in range(TW + 30, TW + 226):
    u = (f - TW - 30) / 195
    for _ in range(rng.poisson(.12 + 1.5 * u ** 1.4)):
        m = rng.choice([69, 73, 76, 81, 85, 88, 93]) ; put(fx, bell(m, .5, .07), f + rng.uniform(0, 1), .020 * (.5 + u), rng.uniform(-.9, .9))
for k, g in ((240, .8), (270, 1.0), (300, .42), (330, .15)):
    for m in (45, 57, 64, 69, 73, 76): put(fx, soft(m, 2.4, .75), TW + k + rng.uniform(0, .25), .085 * g, rng.uniform(-.6, .6))
    for _ in range(int(60 * g)): put(fx, tick(.05, rng.choice([81, 85, 88, 93])), TW + k + abs(rng.normal(0, .5)), g, rng.uniform(-1, 1))
for k in (0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360, 390): put(fx, tick(.13 if k < 300 else .20), TW + k)
# ---- typing: soft low keys
for f, ch in zip(TL.TYPE, TL.LINE):
    lo = 150 if ch == " " else rng.uniform(190, 230); put(fx, thud(lo, .16, .022), f, .30, rng.uniform(-.15, .25)); put(fx, filt(noise(.05), 400, 1500) * ad(.05, .003, .010), f, .30, rng.uniform(-.15, .25)); put(fx, filt(noise(.05), 300, 1000) * ad(.05, .003, .010), f + 2.2, .09)

# ---- music: A major with added notes, one chord a bar of 2 s, starts with the piano key
P0 = S["piano"]; bars = (TW - P0) / 60
CH = [(45, (57, 61, 64, 71)), (42, (57, 61, 64, 69)), (38, (57, 62, 66, 73)), (40, (56, 59, 66, 71)), (45, (57, 61, 64, 71))]
def pad(ms, d, g, bright=900):
    x = np.zeros((int(d * SR), 2))
    for m in ms:
        for c, det in ((0, -.05), (1, .05), (0, .02), (1, -.03)):
            s = sum(sine(mid(m + det) * k, d, rng.uniform(0, 6.28)) / k ** 1.5 for k in (1, 2, 3, 4)); x[:, c] += s
    e = swell(d, min(.9, d * .35), min(1.2, d * .4))[:, None]; return np.stack([filt(x[:, 0], 90, bright), filt(x[:, 1], 90, bright)], 1) * e * g
def putst(x, f): i = int(f / TL.FPS * SR); mus[i:i + len(x)] += x[:len(mus) - i]
drone = pad((45, 52), (P0 - S["door"]) / 30 + 1.5, .012, 420); putst(drone, S["door"])                       # a very low bed before the music
order = [0, 1, 2, 3, 0]; f = P0; b = 0
while f < TW - 5:
    L = min(60, TW - f) / 30; r, ms = CH[order[b % 5]]; u = (f - P0) / (TW - P0); put(mus, sine(mid(r - 12), L + .8) * swell(L + .8, .06, .8) + .4 * sine(mid(r), L + .8) * swell(L + .8, .06, .8), f, .09 + .10 * u, 0); putst(pad(ms, L + .9, .010 + .013 * u, 700 + 900 * u), f)
    st = 15 if u < .55 else 7.5; k = 0; ar = [ms[0] + 12, ms[2] + 12, ms[1] + 12, ms[3] + 12, ms[2] + 12, ms[1] + 24, ms[3] + 12, ms[2] + 12]
    while k < L * 30 - .1:
        put(mus, soft(ar[int(k / st) % 8] if not (b == 0 and k == 0) else 69, 1.8, .55), f + k, .075 + .05 * u, .5 * math.sin(k + b)); k += st
    if u > .2:
        for k in range(0, int(L * 30), 15): put(mus, thud(58, .4, .13), f + k, .16 + .20 * u, 0)
    f += 60; b += 1
# quiet turn: slow chords, no beat, wide, then up to the one blink
for (r, ms), a, L, g in ((CH[0], 0, 4.0, .016), (CH[2], 90, 4.0, .021), (CH[1], 165, 3.4, .025), (CH[2], 215, 2.2, .020), (CH[0], 240, 4.2, .030)):
    putst(pad(tuple(ms) + (ms[1] + 12, ms[2] + 12), L, g, 1100), TW + a); put(mus, sine(mid(r - 12), L) * swell(L, .4, 1.4), TW + a, .15, 0)
for a, m in ((30, 76), (60, 73), (90, 78), (120, 81), (150, 85), (180, 83), (210, 88), (240, 93)): put(mus, soft(m, 3, 1.1), TW + a, .085, .25 * math.sin(a))

def reverb(x, d=2.4, hi=2600, wet=.2):
    n = int(d * SR); out = np.zeros_like(x); L = len(x) + n
    for c in (0, 1): ir = filt(rng.normal(size=n), 180, hi, 1) * np.exp(-np.arange(n) / SR * 6.9 / d) * np.minimum(1, np.arange(n) / SR / .012); ir /= np.sqrt((ir ** 2).sum()); out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir, L), L)[:len(x)]
    return x + wet * out
mus = reverb(mus, 3.0, 2200, .34); fx = reverb(fx, 1.7, 2600, .16)
t = np.arange(len(mus)) / SR * 30; mus *= np.interp(t, [0, TW + 270, TW + 330, TW + 372, TW + 395], [1, 1, .45, .06, 0])[:, None]     # the music leaves, then silence
x = (mus * .95 + fx)[:N]; e = np.minimum(1, np.arange(N) / (SR * .01)) * np.minimum(1, (N - np.arange(N)) / (SR * .03)); x *= e[:, None]
g = float(os.environ.get("GAIN", "1")); x = x * g; th = .60; a = np.abs(x); x = np.where(a > th, np.sign(x) * (th + (.84 - th) * np.tanh((a - th) / (.84 - th))), x)   # soft top, never clips
o = wave.open(sys.argv[1], "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1, 1) * 32767 + rng.uniform(-.5, .5, x.shape)).astype("<i2").tobytes()); o.close()
print("peak", np.abs(x).max(), "length", N / SR)
