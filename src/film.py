"""film.py <exr dir> <out.mp4> <wav> [scale] [first last] : build the film from the frames. Missing frames use the nearest one (rough cut)."""
import sys, os, json, subprocess, numpy as np, re
from multiprocessing import Pool
import post, timeline as TL
D, OUT, WAV = sys.argv[1:4]; SC = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; A, B = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, TL.N)
W, H = int(TL.W * SC) // 2 * 2, int(TL.H * SC) // 2 * 2; HAVE = {}
for p in os.listdir(D):
    m = re.match(r"([a-z]+)_(\d+)\.exr", p)
    if m: HAVE.setdefault(m[1], []).append(int(m[2]))
LINE = post.load(D + "/line.exr")[:, :, 0] if os.path.exists(D + "/line.exr") else None; ADV = json.load(open(D + "/line.json")) if LINE is not None else None
WARM = np.array([1.0, .56, .22], np.float32)
def cursor(f):
    a = np.zeros((TL.H, TL.W, 3), np.float32); a += np.array([.0010, .0026, .0036], np.float32); x0, y0, x1, y1 = TL.BAR
    on = TL.cursor_on(f); l = 1.0 if on else (.10 if TL.cursor_on(f - 1) and f > 0 else 0)
    if TL.TYPE[0] <= f < TL.GONE + 1 and LINE is not None:
        k = sum(f >= t for t in TL.TYPE); u = min(1, (f - TL.TYPE[k - 1] + 1) / 4); u = 1 - (1 - u) ** 3; ad = ADV[k - 1] + (ADV[k] - ADV[k - 1]) * u
        end = x0 - 9; base = 707; sh = end - (100 + ad); X = np.arange(TL.W) - sh; i = np.floor(X).astype(int); fr = X - i; ok = (i >= 0) & (i < LINE.shape[1] - 1) & (np.arange(TL.W) < end); i = np.clip(i, 0, LINE.shape[1] - 2)
        t = np.zeros((300, TL.W), np.float32); t[:] = (LINE[:, i] * (1 - fr) + LINE[:, i + 1] * fr) * ok; a[base - 150:base + 150] += t[..., None] * np.array([1, .70, .42], np.float32) * 1.15 * (1.0 if f < TL.GONE else .06)
    if l: a[y0:y1, x0:x1] = WARM * 7 * l
    return a
def small(a): return a if a.shape[1] == W else (post._down(a, 2)[:H, :W] if SC == .5 else a)
def frame(f):
    n, t, L, d = TL.world_at(f); e = TL.env(f)
    if n == "cursor": a = small(cursor(f))[:H, :W]; y = post.tone(post.glow(a) * post.vignette(H, W)); return post.u8(y + post.grain(H, W, f) * .55).tobytes()
    if e == 0: return post.u8(np.zeros((H, W, 3), np.float32) + .012 * np.array([.3, .8, 1.1]) + post.grain(H, W, f) * .45).tobytes()
    if n not in HAVE: return np.full((H, W, 3), 60, np.uint8).tobytes()
    k = t
    if n == "town" and (t < 30 or t >= 240): x = t % 30; k = t - x + (0 if x == 0 else 1 if x < 15 else 15 if x == 15 else 16)    # camera stands still, light is on or off
    q = min(HAVE[n], key=lambda v: abs(v - k)); a = post.load(f"{D}/{n}_{q:04d}.exr")
    a = (a if a.shape[1] == W else small(a))[:H, :W]
    return post.u8(post.develop(a, n, t / TL.FPS, f, e)).tobytes()
if __name__ == "__main__":
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-"]
    if WAV != "-": cmd += ["-ss", str(A / 30), "-t", str((B - A) / 30), "-i", WAV, "-c:a", "aac", "-b:a", "256k"]
    cmd += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", os.environ.get("CRF", "17"), "-maxrate", "9.5M", "-bufsize", "19M", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for b in pool.imap(frame, range(A, B), chunksize=6): p.stdin.write(b)
    p.stdin.close(); print("ffmpeg", p.wait(), OUT, os.path.getsize(OUT) / 1e6, "MB")
