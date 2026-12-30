"""Tools for the Blender figure scripts: soft shapes from distance fields, flat cuts, dowel holes and STL export."""
import math, os, sys
import bpy, bmesh
import numpy as np
import openvdb as vdb
from mathutils import Matrix, Vector
from params import *

OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
V = Vector


# ---- distance fields, all take arrays x, y, z
def ellipsoid(p, c, r):
    q = [(a - b) for a, b in zip(p, c)]
    k0 = np.sqrt(sum((a / b) ** 2 for a, b in zip(q, r)))
    k1 = np.sqrt(sum((a / (b * b)) ** 2 for a, b in zip(q, r)))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def cone2(p, a, ra, b, rb):                         # capsule with two radii in 2D
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = np.clip(((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2 + (rb - ra) / math.sqrt(L2) * 0, 0, 1)
    return np.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy) - (ra + t * (rb - ra))


def rounded(d2, h, half, r):                        # flat body from a 2D field with rounded edges
    a, b = d2 + r, np.abs(h) - half + r
    return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - r


def mesh(name, field, lo, hi, step):
    n = [int(math.ceil((b - a) / step)) + 1 for a, b in zip(lo, hi)]
    ax = [a + step * np.arange(k) for a, k in zip(lo, n)]
    d = np.clip(field(np.meshgrid(*ax, indexing="ij")), -3 * step, 3 * step).astype(np.float32)
    g = vdb.FloatGrid(3 * step)
    g.copyFromArray(d)
    pts, quads = g.convertToQuads(isovalue=0.0)
    me = bpy.data.meshes.new(name)
    me.from_pydata((pts * step + np.array(lo)).tolist(), [], quads.tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return ob


# ---- tools for the flat cuts
def boolean(ob, tool, op):
    m = ob.modifiers.new("b", "BOOLEAN")
    m.operation, m.object, m.solver = op, tool, "MANIFOLD"
    bpy.context.view_layer.objects.active = ob
    bpy.context.view_layer.update()
    bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(tool)


def frame(o, z, x=None):
    z = V(z).normalized()
    x = V(x) if x else (V((1, 0, 0)) if abs(z.x) < 0.9 else V((0, 1, 0)))
    y = z.cross(x).normalized()
    x = y.cross(z)
    return Matrix.Translation(V(o)) @ Matrix((x, y, z)).transposed().to_4x4()


def prism(pts, h, m):                               # outline in x, y extruded along z of the frame m
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((a, b, 0)) for a, b in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, h))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    if m.determinant() < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new("t")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("t", me)
    ob.matrix_world = m
    bpy.context.collection.objects.link(ob)
    return ob


circle = lambda r, n=64: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
SQ = [(-160, -160), (160, -160), (160, 160), (-160, 160)]
cut = lambda ob, o, n: boolean(ob, prism(SQ, 150, frame(o, n)), "DIFFERENCE")      # remove the side the normal points to
hole = lambda ob, p, n, depth, r=DOWEL_HOLE / 2: boolean(ob, prism(circle(r), depth + 0.5, frame(V(p) - V(n) * 0.5, n)), "DIFFERENCE")


def save(ob, name):
    ob.name = name
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)      # STL readers weld points this close, so do it here and check the result
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bad = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=True)
    parts, seen = 0, set()
    for v in bm.verts:
        if v.index not in seen:
            parts, st = parts + 1, [v]
            while st:
                w = st.pop()
                if w.index not in seen:
                    seen.add(w.index)
                    st += [e.other_vert(w) for e in w.link_edges]
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.wm.stl_export(filepath=f"{OUT}/{name}.stl", export_selected_objects=True, forward_axis="Y", up_axis="Z")
    print(f"PART {name:14s} open edges {bad}, pieces {parts}, {vol/1000:.2f} cm3, triangles {len(ob.data.polygons)}")


def copy_of(src):
    ob = src.copy()
    ob.data = src.data.copy()
    bpy.context.collection.objects.link(ob)
    return ob


def slot(w, l, grow, n=16):                         # rounded bar outline
    r = w / 2 + grow
    a = [math.pi * i / n for i in range(n + 1)]
    return [(l / 2 - w / 2 + r * math.sin(t), -r * math.cos(t)) for t in a] + [(-l / 2 + w / 2 - r * math.sin(t), r * math.cos(t)) for t in a]


def button(outline, r, low, name, m):               # rounded pin standing on its flat end
    def f(p):
        return np.maximum(rounded(outline(p), p[2], low, r), -p[2])
    ob = mesh(name, f, (-7, -7, -1), (7, 7, low + 1), 0.15)
    cut(ob, (0, 0, 0), (0, 0, -1))
    ob.data.transform(m)
    ob.data.update()
    return ob


def grip(outline, bar, s, x0):                      # arm: rounded outside, open clip for the bar at the top
    def f(p):
        dy, dz = p[1] - bar[0], p[2] - bar[1]
        flare = np.maximum(dz - (CLIP_R - 1.8), 0) * 0.9
        gap = np.minimum(np.hypot(dy, dz) - CLIP_D / 2, np.maximum(np.abs(dy) - CLIP_MOUTH / 2 - flare, -dz))
        body = rounded(outline(p[1], p[2]), p[0] - s * (x0 + ARM_T / 2 - 2), ARM_T / 2 + 2, 2.6)
        return np.maximum(body, -gap)
    return f
