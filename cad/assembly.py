"""Puts all exported parts together in Blender: checks collisions, tipping and overhangs, or renders one view.
usage: blender -b --factory-startup -P assembly.py -- <stl folder> check
       blender -b --factory-startup -P assembly.py -- <stl folder> <front|angle|side|dial|plates> <out.png> [kg]"""
import itertools, json, math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from params import *

V = Vector
ARG = sys.argv[sys.argv.index("--") + 1:]
DIR, MODE = ARG[:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
COLOR = {"black": (.018, .02, .025), "white": (.85, .85, .83), "orange": (.95, .28, .02), "grey": (.22, .24, .26),
         "red": (.65, .02, .02), "blue": (.02, .12, .55), "yellow": (.9, .55, .01), "green": (.02, .28, .06),
         "brown": (.55, .27, .09), "pink": (.9, .36, .38)}
info = json.load(open(f"{DIR}/hamster.json"))
PART = {**{n: i["color"] for n, i in info.items()}, "bench": "red", "towel": "white", "base": "black", "bar": "grey", "frame": "black"}
DOWN = {**{n: V(i["down"]) for n, i in info.items()}, "bench": V((0, 0, 1)), "towel": V((1, 0, 0))}   # points to the print bed
PLATE_COLOR = {"25": "red", "20": "blue", "15": "yellow", "10": "green", "5": "white", "2-5": "red", "1-25": "grey"}
SET = ["25", "20", "20", "15", "10", "5", "2-5", "1-25"]       # one side
KG = {k: float(k.replace("-", ".")) for k in PLATES}
XP = SHAFT / 2 + FLANGE_T
mats, meshes = {}, {}


def mat(c):
    if c not in mats:
        m = bpy.data.materials.new(c)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*COLOR[c], 1)
        b.inputs["Roughness"].default_value = 0.5
        mats[c] = m
    return mats[c]


def load(name):
    if name not in meshes:
        bpy.ops.wm.stl_import(filepath=f"{DIR}/{name}.stl", forward_axis="Y", up_axis="Z")
        o = bpy.context.object
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(o.data)
        bm.free()
        meshes[name] = o.data
        bpy.data.objects.remove(o)
    return meshes[name]


def put(name, color, m=Matrix(), label=None):
    o = bpy.data.objects.new(label or name, load(name))
    o.matrix_world = m
    o.data.materials.clear()
    o.data.materials.append(mat(color))
    top = PLATES[name[6:-2]][1] - RAISED if name.startswith("plate") else None
    if top and MODE != "check":                                         # filament change for the raised numbers
        o.data.materials.append(mat("black" if color in ("white", "yellow") else "white"))
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, top), plane_no=(0, 0, 1))
        bm.to_mesh(o.data)
        bm.free()
        for p in o.data.polygons:
            p.material_index = int(p.center.z > top + 0.05)
    bpy.context.collection.objects.link(o)
    return o


def centred(name):                                  # plate or tile moved to the origin
    c = [v.co for v in load(name).vertices]
    return Matrix.Translation((-(min(p.x for p in c) + max(p.x for p in c)) / 2, -(min(p.y for p in c) + max(p.y for p in c)) / 2, 0))


def split(kg):                                      # plates for one side, heaviest first
    rest, out = (kg - 20) / 2, []
    for k in SET:
        if rest >= KG[k] - 1e-6:
            out.append(k)
            rest -= KG[k]
    assert abs(rest) < 1e-6, kg
    return out


def on_bar(plates, sides=(-1, 1)):
    objs = []
    for s in sides:
        x = XP
        for k in plates + ["collar"]:
            t = COLLAR_T if k == "collar" else PLATES[k][1]
            n = "collar" if k == "collar" else f"plate-{k}kg"
            turn = Matrix(((0, 0, s, 0), (s, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
            hang = 0 if k == "collar" else (PLATE_HOLE - BAR_D) / 2
            m = Matrix.Translation((s * x, BAR_Y, BAR_Z - hang)) @ turn @ (COLLAR_C if k == "collar" else centred(n))
            objs.append(put(n, "grey" if k == "collar" else PLATE_COLOR[k], m, f"{n}@{s}"))
            x += t
    return objs


def on_pegs(plates):
    objs = []
    for s in (-1, 1):
        z = BASE_T
        for k in plates:
            objs.append(put(f"plate-{k}kg", PLATE_COLOR[k], Matrix.Translation((s * PEG_XY[0], PEG_XY[1], z)) @ centred(f"plate-{k}kg"), f"peg-{k}@{s}"))
            z += PLATES[k][1]
    return objs


def dial(kg, turn=0.0):                              # number wheels, turned so that the digits of kg face the window
    t = f"{kg:05.1f}".replace(".", ",")
    e = math.radians(W_EL)
    local = Matrix(((0, 0, 1, 0), (-math.cos(e), -math.sin(e), 0, 0), (math.sin(e), -math.cos(e), 0, 0), (0, 0, 0, 1)))
    objs = []
    for i, (name, want) in enumerate(zip(ROW, (t[0].replace("0", ""), t[1], t[2], t[3:]))):
        a = math.radians(-36 * WHEELS[name].index(want) + turn)
        m = Matrix.Translation(((i - 2.5) * W_PITCH, DIAL_Y, DIAL_Z)) @ local @ Matrix.Rotation(a, 4, "Z")
        objs.append(put("wheel-core", "black", m, f"core@{i}"))
        objs.append(put(f"wheel-{name}", "white", m, f"wheel-{name}@{i}"))
    return objs


def comb():
    return put("comb", "grey", Matrix.Translation((0, DIAL_Y + W_R - COMB_PRE, BASE_T - 5)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, -80), (0, 0, 0, 1))))


def sign():                                         # fixed "kg" in its seat
    e, d = math.radians(W_EL), FR_IN + FR_T - KG_POCKET
    return put("kg-sign", "white", Matrix(((1, 0, 0, 2 * W_PITCH), (0, math.sin(e), -math.cos(e), DIAL_Y - d * math.cos(e)), (0, math.cos(e), math.sin(e), DIAL_Z + d * math.sin(e)), (0, 0, 0, 1))))


axle = lambda: put("axle", "grey", Matrix.Translation(((KG_X + 3.5 - FR_X - FR_CHEEK) / 2, DIAL_Y, DIAL_Z)) @ Matrix.Translation((0, -60, 0)))


# the collar's mouth does not change its outline box in x, but in y: use its round part
cc = [v.co for v in load("collar").vertices]
COLLAR_C = Matrix.Translation((-(min(p.x for p in cc) + max(p.x for p in cc)) / 2, -(min(p.y for p in cc) + COLLAR_D / 2), 0))
fixed = [put(n, c) for n, c in PART.items()] + [comb(), axle(), sign()]


def props(me, m=Matrix()):
    bm = bmesh.new()
    bm.from_mesh(me)
    open_edges = sum(1 for e in bm.edges if not e.is_manifold)
    vol, com = 0.0, V((0, 0, 0))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for f in bm.faces:
        a, b, c = (v.co for v in f.verts)
        d = a.dot(b.cross(c)) / 6
        vol += d
        com += d * (a + b + c) / 4
    bm.free()
    return open_edges, vol, m @ (com / vol)


def overlap(a, b):
    t = a.copy()
    t.data = a.data.copy()
    bpy.context.collection.objects.link(t)
    mod = t.modifiers.new("i", "BOOLEAN")
    mod.operation, mod.object, mod.solver = "INTERSECT", b, "MANIFOLD"
    bpy.context.view_layer.update()
    me = t.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v = props(me)[1] if len(me.polygons) else 0.0
    bpy.data.objects.remove(t)
    return v


def box(o):
    p = [o.matrix_world @ V(c) for c in o.bound_box]
    return [min(q[i] for q in p) for i in range(3)], [max(q[i] for q in p) for i in range(3)]


def pieces(me):
    bm, n, seen = bmesh.new(), 0, set()
    bm.from_mesh(me)
    for v in bm.verts:
        if v.index not in seen:
            n, st = n + 1, [v]
            while st:
                w = st.pop()
                if w.index not in seen:
                    seen.add(w.index)
                    st += [e.other_vert(w) for e in w.link_edges]
    bm.free()
    return n


def collisions(objs, label):
    bpy.context.view_layer.update()
    bx, n, bad = {o: box(o) for o in objs}, 0, 0
    for a, b in itertools.combinations(objs, 2):
        if all(bx[a][0][i] < bx[b][1][i] - 0.01 and bx[b][0][i] < bx[a][1][i] - 0.01 for i in range(3)):
            n += 1
            v = overlap(a, b)
            if v > 0.3:
                bad += 1
                print(f"OVERLAP {label}: {a.name} / {b.name}: {v:.2f} mm3")
    print(f"CHECK {label}: {len(objs)} parts, {n} close pairs, {bad} overlaps")


if MODE == "check":
    need = [w / 2 for w in range(40, 436, 5)]               # every weight from 20 to 217.5 kg
    for w in need:
        split(w)
        for o in dial(w):
            bpy.data.objects.remove(o)
    print(f"WEIGHTS {len(need)} steps from {need[0]} to {need[-1]} kg: plates and number wheels are enough")
    for n in sorted(PART) + ["comb", "axle", "kg-sign", "wheel-core", "collar", "dowel"] + [f"wheel-{k}" for k in WHEELS] + [f"plate-{k}kg" for k in PLATES]:
        me = load(n)
        oe, vol, _ = props(me)
        d = DOWN.get(n, V((0, 0, -1)))
        bed = max(d.dot(v.co) for v in me.vertices)
        bedA = hang = 0.0
        for p in me.polygons:
            k = p.normal.dot(d)
            if k > 0.98 and d.dot(p.center) > bed - 0.05:
                bedA += p.area
            elif k > math.cos(math.radians(35)):        # flatter than 35 degrees above the horizontal
                hang += p.area
        print(f"PART {n:16s} open {oe}  pieces {pieces(me)}  {vol/1000:7.2f} cm3  bed {bedA:7.1f} mm2  flat overhang {hang:6.1f} mm2")
    for turn in (0, 9, 18, 27):                             # the comb is a spring: count it only in the resting position
        w = dial(167.5, turn)
        collisions([o for o in fixed if o.name in ("base", "frame", "axle", "bench", "kg-sign") or (turn == 0 and o.name == "comb")] + w, f"number wheels turned by {turn} degrees")
        if turn == 18:
            print(f"DIAL furthest point behind the axle {max((o.matrix_world @ v.co).y for o in w for v in o.data.vertices) - DIAL_Y:.2f} mm")
        for o in w:
            bpy.data.objects.remove(o)
    pegs = on_pegs(SET)
    collisions(fixed + pegs + dial(217.5), "spare plates on the pegs")
    for o in pegs:
        bpy.data.objects.remove(o)
    full = on_bar(SET)
    collisions(fixed + full, "all plates on the bar")
    # tipping with every plate on one side only: solid plates, everything else counted at 35 % of its volume
    rho, light = 1.27e-3, 0.35
    parts = [(props(o.data)[1] * rho * light, props(o.data, o.matrix_world)[2].y) for o in fixed]
    m_fix = sum(m for m, _ in parts)
    both = parts + [(props(o.data)[1] * rho, props(o.data, o.matrix_world)[2].y) for o in full]
    print(f"TIP front to back: centre of mass y {sum(m * y for m, y in both) / sum(m for m, _ in both):.1f} mm with all plates on the bar, base from {BASE_Y[0]} to {BASE_Y[1]} mm")
    side = [(props(o.data)[1] * rho, props(o.data, o.matrix_world)[2].x) for o in full if o.name.endswith("@1")]
    ms = sum(m for m, _ in side)
    xs = sum(m * x for m, x in side) / ms
    print(f"TIP figure and base {m_fix:.0f} g, one side {ms:.0f} g at x {xs:.0f} mm, edge at {BASE_X} mm, centre of mass x {ms*xs/(ms+m_fix):.1f} mm")
    arm = ms * (xs - ARM_X - ARM_T / 2)
    print(f"CLIP pull on the far clip {arm / (2 * ARM_X + ARM_T) * 9.81e-3:.2f} N")
    sys.exit()

# ---------------- render
kg = float(ARG[3]) if len(ARG) > 3 else 70.0
scene = bpy.context.scene
if MODE == "plates":                                # the whole set lying side by side, both sides of the bar
    for o in fixed:
        bpy.data.objects.remove(o)
    x = -(sum(PLATES[k][0] + 7 for k in SET) - 7) / 2
    for k in SET:
        d = PLATES[k][0]
        for y in (-26, 26):
            put(f"plate-{k}kg", PLATE_COLOR[k], Matrix.Translation((x + d / 2, y, 0)) @ centred(f"plate-{k}kg"), f"{k}@{y}")
        x += d + 7
else:
    use = split(kg)
    on_bar(use)
    left = list(SET)
    for k in use:
        left.remove(k)
    on_pegs(left)
    dial(kg)
floor = bpy.data.meshes.new("floor")
floor.from_pydata([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new("floor", floor)
COLOR["floor"] = (.8, .82, .84)
floor.materials.append(mat("floor"))
scene.collection.objects.link(fo)
for me in meshes.values():
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(35))
for pos, e, size in (((-250, -350, 450), 2.6e6, 250), ((380, -200, 250), 1.0e6, 300), ((0, 400, 400), 1.2e6, 300)):
    L = bpy.data.lights.new("l", "AREA")
    L.energy, L.size = e, size
    lo = bpy.data.objects.new("l", L)
    lo.location = pos
    lo.rotation_euler = (V((0, 0, 50)) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(lo)
w = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .93, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.45
scene.world = w
cam = bpy.data.cameras.new("c")
cam.lens, cam.clip_end = 70, 5000
co = bpy.data.objects.new("c", cam)
co.location = {"front": (0, -520, 260), "angle": (-330, -400, 300), "side": (-560, -60, 170), "dial": (-60, -260, 170), "plates": (0, -390, 660)}[MODE]
co.rotation_euler = (V((0, DIAL_Y, 22) if MODE == "dial" else (0, 0, 0) if MODE == "plates" else (0, -8, 48)) - co.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(co)
scene.camera = co
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = (1800, 800) if MODE == "plates" else (1100, 850)
scene.view_settings.view_transform = "Standard"
scene.render.filepath = os.path.abspath(ARG[2])
bpy.ops.render.render(write_still=True)
