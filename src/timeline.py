"""One timeline for render, picture assembly, sound and checks. 30 fps. A beat is 15 frames."""
FPS = 30
W, H = 1080, 1350
BAR = (693, 601, 707, 749)      # x0,y0,x1,y1 of the bar in the picture (exclusive end)
T0 = 112                        # first change
BEAT = 15
# name, beats, dark frames at the end
_W = [
 ("door", 3, 9), ("match", 2, 7), ("candle", 3, 0), ("smoke", 3, 0), ("lighthouse", 3, 8),
 ("hourglass", 2, 7), ("clock", 2, 6), ("piano", 2, 6), ("record", 2, 6),
 ("thermo", 2, 5), ("rocket", 2, 5), ("float", 2, 0),
 ("honey", 1, 4), ("rain", 1, 4), ("tent", 1, 4), ("ufo", 1, 4),
 ("road", 1, 4), ("bulb", 1, 4), ("books", 1, 4), ("mic", 2, 5), ("cat", 2, 5),
]
WORLDS = []                     # (name, first frame, end frame, dark)
_f = T0
for _n, _b, _d in _W:
    WORLDS.append((_n, _f, _f + _b * BEAT, _d)); _f += _b * BEAT
TOWN = _f                       # tower window, then the pull back
PULL0, PULL1 = TOWN + 30, TOWN + 225
UNISON = 240                    # frames after TOWN: all windows blink together at 240 and 270,
KEEP = {300: .38, 330: .05}     # then every blink fewer come back, from 360 only one
TOWN_END = TOWN + 420
CUR = TOWN_END                  # cursor again
TYPE0 = CUR + 64
LINE = "say something."
# frames after TYPE0 at which each letter lands: slow, a little uneven, a pause after "say"
_g = [0, 7, 6, 9, 13, 7, 6, 6, 7, 6, 7, 6, 7, 12]
TYPE = []
_t = TYPE0
for g in _g: _t += g; TYPE.append(_t)
N = CUR + 278                   # must keep (N-8-T0) % 30 == 0 style loop, see cursor_on
GONE = N - 8 - 15               # the text goes dark here, on the last blink off

def cursor_on(f):
    """is the plain cursor lit (opening and end)"""
    if f < T0: return (f + 8) % 30 < 15
    if f < TYPE0: return (f - CUR) % 30 < 15
    if f < TYPE[-1] + 17: return True
    return (f - (N - 8)) % 30 < 15

def world_at(f):
    for n, a, b, d in WORLDS:
        if a <= f < b: return n, f - a, b - a, d
    if TOWN <= f < TOWN_END: return "town", f - TOWN, TOWN_END - TOWN, 9
    return "cursor", f, 0, 0

def env(f):
    """light of the whole picture, 0 to 1, for the dark moment of the blink"""
    n, t, L, d = world_at(f)
    if n == "cursor": return 1.0
    e = 1.0
    if n not in ("smoke",): e = (0.5, 1.0)[min(t, 1)]
    if d:
        k = L - t               # frames left
        if k <= d: e = min(e, 0.3 if k == d else 0.0)
    return e

if __name__ == "__main__":
    for n, a, b, d in WORLDS: print(f"{n:11s} {a:5d} {b:5d}  {a/FPS:6.2f}s  {(b-a)/FPS:.2f}s")
    print("town", TOWN, TOWN_END, "cursor", CUR, "type", TYPE[0], TYPE[-1], "gone", GONE, "N", N, N / FPS)
    on = [cursor_on(f) for f in range(N)]
    s = [f for f in range(N) if (f < T0 or f >= CUR) and on[f] and (f == 0 or not on[f-1])]
    print("cursor on at", s, "last", on[N-1], "gone is dark", on[GONE])
