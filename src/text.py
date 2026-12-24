"""renders the last line once as a mask (linear EXR, 2x width) and saves where every letter ends"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, rig, json, timeline as TL
out = sys.argv[-1]; s = rig.reset(64, 100); s.render.resolution_x = 1400; s.render.resolution_y = 300; rig.ambient((0, 0, 0), 0); s.cycles.use_denoising = False; s.cycles.device = 'CPU'
f = bpy.data.fonts.load(bpy.utils.resource_path('LOCAL') + "/datafiles/fonts/Inter.woff2"); E = 118
def w(t):
    c = bpy.data.curves.new("t", 'FONT'); c.body = t; c.font = f; c.size = E / 100; o = bpy.data.objects.new("t", c); s.collection.objects.link(o); bpy.context.view_layer.update(); r = max(v[0] for v in o.bound_box); bpy.data.objects.remove(o); return r
adv = [(w(TL.LINE[:k] + "|") - w("|")) * 100 for k in range(len(TL.LINE) + 1)]
c = bpy.data.curves.new("t", 'FONT'); c.body = TL.LINE; c.font = f; c.size = E / 100; c.materials.append(rig.emis((1, 1, 1), 1)); o = bpy.data.objects.new("t", c); s.collection.objects.link(o)
# picture: baseline at y=150 of 300, text starts at x=100 of 1400
cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); s.collection.objects.link(co); s.camera = co; cd.type = 'ORTHO'; cd.ortho_scale = 14.0; co.location = (6.0, 0, 5)
bpy.context.view_layer.update(); x0 = min(v[0] for v in o.bound_box); xs = [v[1] for v in o.bound_box]; print("E size check", x0, min(xs), max(xs), adv)
s.render.filepath = out + "/line.exr"; bpy.ops.render.render(write_still=True); json.dump(adv, open(out + "/line.json", "w")); print("DONE text")
