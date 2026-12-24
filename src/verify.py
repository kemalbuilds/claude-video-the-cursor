"""verify.py film.mp4 : measures the finished film itself (decoded frames)"""
import subprocess, sys, numpy as np, timeline as TL
W, H = TL.W, TL.H; p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", sys.argv[1], "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
Y = []; first = last = None; res = {}; n = 0; dark = []
want = {}
for w, a, b, d in TL.WORLDS + [("tower", TL.TOWN, TL.TOWN + 15, 0), ("cursor start", 0, 6, 0), ("cursor end", TL.CUR, TL.CUR + 14, 0), ("typed", TL.TYPE[-1] + 8, TL.TYPE[-1] + 14, 0)]: want[a + min(6, (b - a) // 2)] = w
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3); m = float(a.mean()); Y.append(m)
    if n == 0: first = a.astype(int)
    last = a
    if a.max() < 40: dark.append(n)
    if n in want:
        r = a[580:775, 670:731, 0].astype(float) * .3 + a[580:775, 670:731, 1] * .6 + a[580:775, 670:731, 2] * .1; c = r[:, 29:32].mean(1); th = .62 * np.percentile(c, 75); rows = np.where(c > th)[0]; g = max(np.split(rows, np.where(np.diff(rows) > 1)[0] + 1), key=len); q = r[g[0] + len(g) // 3:g[-1] - len(g) // 3].mean(0); xs = np.where(q > .80 * q.max())[0]
        e = [s for s in np.split(xs, np.where(np.diff(xs) > 1)[0] + 1) if s[0] <= 30 <= s[-1]]; e = e[0] if e else xs; print(f"{want[n]:13s} frame {n:5d}  x {670 + e[0]}..{670 + e[-1] + 1}  middle {670 + (e[0] + e[-1] + 1) / 2:.1f}   y {580 + g[0]}..{580 + g[-1] + 1}")
    n += 1
d = np.abs(first - last.astype(int)); print("frames", n, "seconds", n / 30, "| first against last: mean difference", round(d.mean(), 2), "max", d.max())
r = np.split(np.array(dark), np.where(np.diff(dark) > 1)[0] + 1); print("dark runs:", [(int(x[0]), len(x)) for x in r]); print("brightest mean", round(max(Y), 1), "biggest jump of mean brightness", round(max(abs(np.diff(Y))), 1))
