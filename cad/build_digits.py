"""White shells of the number wheels and the fixed "kg" sign, characters cut right through so that the black core shows.
Small webs hold the inner islands of 0, 4, 6, 8, 9 and g, like on a stencil.
A shell stands on its side, face 0 looks to +x, the next faces follow counter-clockwise.
usage: blender -b --factory-startup -P build_digits.py -- <output folder> [bold TTF font]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *

ARGS = sys.argv[sys.argv.index("--") + 1:]
FONT = bpy.data.fonts.load(ARGS[1] if len(ARGS) > 1 else "C:/Windows/Fonts/arialbd.ttf")     # a bold font
DEC = lambda r: [(r / math.cos(math.pi / 10) * math.cos(math.pi * (2 * i + 1) / 10), r / math.cos(math.pi / 10) * math.sin(math.pi * (2 * i + 1) / 10)) for i in range(10)]
WEB_W = 1.1
# web of a character: x position and y range as fractions of its outline box
WEB = {"0": (.5, -.1, 1.1), "8": (.5, -.1, 1.1), "6": (.52, -.1, .35), "9": (.48, .65, 1.1), "4": (.42, -.1, .4), "g": (.42, .65, 1.1)}


def letter(ch, size):                               # solid character on its baseline, height -1 to 1
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.font, cu.size, cu.extrude = ch, FONT, size, 1.0
    t = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(t)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    assert all(e.is_manifold for e in bm.edges), ch
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("t", me)
    bpy.context.collection.objects.link(ob)
    bb = lambda i: (min(v.co[i] for v in me.vertices), max(v.co[i] for v in me.vertices))
    (x0, x1), (y0, y1) = bb(0), bb(1)
    if ch in WEB:
        f, a, b = WEB[ch]
        x, h = x0 + f * (x1 - x0), y1 - y0
        boolean(ob, prism([(x - WEB_W / 2, y0 + a * h), (x + WEB_W / 2, y0 + a * h), (x + WEB_W / 2, y0 + b * h), (x - WEB_W / 2, y0 + b * h)], 4, frame((0, 0, -2), (0, 0, 1))), "DIFFERENCE")
    return ob, x0, x1, y0, y1


SIZE = 10 * W_CAP / letter("H", 10)[4]
bpy.data.objects.remove(bpy.context.collection.objects[-1])


def engrave(ob, t, m):                              # cut the text through; m: x to the right, y up, z out of the face, origin in the middle
    chars = [letter(c, SIZE * (0.82 if t == "kg" else 1)) for c in t]
    width = sum(c[2] - c[1] for c in chars) + 0.7 * (len(chars) - 1)
    assert width < WIN_W - 1.5 or t != "kg" and width < WIN_W - 0.5, (t, width)
    low, high = (min(c[3] for c in chars), max(c[4] for c in chars)) if t == "kg" else (0, W_CAP)
    x = -width / 2
    for o, x0, x1, *_ in chars:
        o.data.transform(m @ Matrix.Translation((x - x0, -(low + high) / 2, 0)))
        x += x1 - x0 + 0.7
        boolean(ob, o, "DIFFERENCE")


for name, faces in WHEELS.items():
    ob = prism(DEC(W_R), W_W, Matrix())
    boolean(ob, prism(DEC(W_R - W_SHELL), W_W + 2, Matrix.Translation((0, 0, -1))), "DIFFERENCE")
    for k, t in enumerate(faces):
        a = math.radians(36 * k)
        n, up = V((math.cos(a), math.sin(a), 0)), V((math.sin(a), -math.cos(a), 0))
        m = Matrix((V((0, 0, 1)), up, n)).transposed().to_4x4()
        m.translation = n * (W_R - W_SHELL / 2) + V((0, 0, W_W / 2))
        engrave(ob, t, m)
    save(ob, f"wheel-{name}")

w, h = WIN_W / 2 - KG_PLAY, WIN_H / 2 - KG_PLAY
ob = prism([(-w, -h), (w, -h), (w, h), (-w, h)], KG_T, Matrix())
engrave(ob, "kg", Matrix.Translation((0, 0, KG_T / 2)))
save(ob, "kg-sign")
