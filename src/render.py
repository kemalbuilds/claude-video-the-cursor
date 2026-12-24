"""blender -b -P render.py -- <outdir> <scale%> <samples> <deadline epoch> world[:t1,t2,..] ...
renders frame numbers inside a world (0 = first frame after the blink); existing files are skipped; stops before the deadline"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, rig, timeline as TL
a = sys.argv[sys.argv.index("--") + 1:]
out, scale, spp, dead = a[0], int(a[1]), int(a[2]), float(a[3]); os.makedirs(out, exist_ok=True)
import worlds, town
ALL = dict(worlds.ALL, town=town.town); last = 0
for spec in a[4:]:
    n, _, fr = spec.partition(":")
    L = {w[0]: w[2] - w[1] - w[3] for w in TL.WORLDS}; L["town"] = TL.TOWN_END - TL.TOWN - 9
    if fr and ".." in fr: p = fr.split(".."); q = p[1].split("/"); fs = list(range(int(p[0]), int(q[0]), int(q[1]) if len(q) > 1 else 1))
    else: fs = [int(x) for x in fr.split(",")] if fr else list(range(L[n]))
    fs = [f for f in fs if not os.path.exists(f"{out}/{n}_{f:04d}.exr")]
    if not fs or time.time() + last * 1.3 + 6 > dead: continue
    t0 = time.time(); s = rig.reset(spp, scale); fn = ALL[n]()
    print("BUILD", n, round(time.time() - t0, 1), flush=True)
    for f in fs:
        if time.time() + last * 1.3 + 2 > dead: print("STOP at", n, f); break
        t0 = time.time(); fn(f / TL.FPS); s.render.filepath = f"{out}/_tmp.exr"
        bpy.ops.render.render(write_still=True); os.replace(f"{out}/_tmp.exr", f"{out}/{n}_{f:04d}.exr"); last = time.time() - t0
        print("FRAME", n, f, round(last, 1), flush=True)
print("DONE")
