"""Turns every part onto its print face and packs the parts by colour onto 250 x 250 mm plates (3MF, one per colour), weight plates in pairs.
Standard library only. usage: make_plates.py <stl folder> <output folder>"""
import json, math, os, struct, sys, zipfile
from params import *

SRC, OUT = sys.argv[1:3]
BED, GAP = 246.0, 5.0
# direction of each part that points down on the bed, default is -z
DOWN = {n: tuple(i["down"]) for n, i in json.load(open(f"{SRC}/hamster.json")).items()}
DOWN.update({"bench": (0, 0, 1), "towel": (1, 0, 0)})
neg = lambda v: tuple(-a for a in v)
PLATE = {
    "0-probe": [("bar", 1), ("arm-left", 1), ("collar", 1), ("plate-1-25kg", 1), ("dowel", 2), ("wheel-core", 1), ("wheel-half", 1), ("axle", 1)],
    "1-schwarz": [("base", 1), ("frame", 1), ("wheel-core", 4), ("eye-left", 3), ("brow-left", 3)],
    "2-weiss": [("belly-white", 1), ("face-white", 1), ("towel", 1), ("dowel", 18), ("wheel-hundreds", 1), ("wheel-digits", 2), ("wheel-half", 1), ("kg-sign", 1)],
    "3-braun": [("body-brown", 1), ("head-brown", 1), ("arm-left", 1), ("arm-right", 1), ("ear-left", 1), ("ear-right", 1)],
    "4-rosa": [("foot-left", 1), ("foot-right", 1), ("nose", 2), ("earinlay-left", 3)],
    "5-rot": [("bench", 1)],
    "6-grau": [("bar", 1), ("collar", 3), ("axle", 1), ("comb", 1)],
    **{f"scheiben/{k.replace('-', ',')}kg": [(f"plate-{k}kg", 2)] for k in PLATES},          # one pair per file
}


def read(name):
    d = open(f"{SRC}/{name}.stl", "rb").read()
    n = struct.unpack_from("<I", d, 80)[0]
    idx, verts, tris = {}, [], []
    for i in range(n):
        v = struct.unpack_from("<9f", d, 84 + 50 * i + 12)
        t = []
        for k in range(3):
            p = tuple(round(c, 4) for c in v[3 * k:3 * k + 3])
            if p not in idx:
                idx[p] = len(verts)
                verts.append(p)
            t.append(idx[p])
        if len(set(t)) == 3:
            tris.append(t)
    return verts, tris


def lay(name):                                      # rotate so that DOWN becomes -z, then move to the origin
    verts, tris = read(name)
    d = DOWN.get(name, (0, 0, -1))
    z = neg(d)
    x = (1.0, 0.0, 0.0) if abs(z[0]) < 0.5 else (0.0, 1.0, 0.0)
    y = (z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0])
    q = [tuple(sum(a * b for a, b in zip(v, w)) for w in (x, y, z)) for v in verts]
    lo = [min(p[i] for p in q) for i in range(3)]
    hi = [max(p[i] for p in q) for i in range(3)]
    return [tuple(p[i] - lo[i] for i in range(3)) for p in q], tris, [hi[i] - lo[i] for i in range(3)]


def pack(items):                                    # simple bottom-left packing of the outline boxes
    placed = []
    for key, w, h in sorted(items, key=lambda i: -i[1] * i[2]):
        best = None
        xs = [0] + [x + a + GAP for _, x, y, a, b in placed]
        ys = [0] + [y + b + GAP for _, x, y, a, b in placed]
        for y in sorted(ys):
            for x in sorted(xs):
                if x + w <= BED and y + h <= BED and all(x + w + GAP <= X or X + A + GAP <= x or y + h + GAP <= Y or Y + B + GAP <= y for _, X, Y, A, B in placed):
                    best = (x, y)
                    break
            if best:
                break
        if not best:
            raise SystemExit(f"{key} does not fit")
        placed.append((key, *best, w, h))
    return placed


os.makedirs(f"{OUT}/scheiben", exist_ok=True)
cache = {}
for plate, parts in PLATE.items():
    for n, _ in parts:
        cache.setdefault(n, lay(n))
    pos = pack([((n, i), cache[n][2][0], cache[n][2][1]) for n, c in parts for i in range(c)])
    mx, my = max(p[1] + p[3] for p in pos), max(p[2] + p[4] for p in pos)
    ox, oy = (256 - mx) / 2, (256 - my) / 2
    ids = {n: i + 1 for i, (n, _) in enumerate(parts)}
    x = ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>']
    for n, _ in parts:
        v, t, _s = cache[n]
        x.append(f'<object id="{ids[n]}" type="model" name="{n}"><mesh><vertices>')
        x += [f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in v]
        x.append("</vertices><triangles>")
        x += [f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in t]
        x.append("</triangles></mesh></object>")
    x.append("</resources><build>")
    x += [f'<item objectid="{ids[k[0]]}" transform="1 0 0 0 1 0 0 0 1 {a+ox:.3f} {b+oy:.3f} 0"/>' for k, a, b, _w, _h in pos]
    x.append("</build></model>")
    with zipfile.ZipFile(f"{OUT}/{plate}.3mf", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", "\n".join(x))
    print(f"{plate}: {len(pos)} parts, {mx:.0f} x {my:.0f} mm, highest {max(cache[n][2][2] for n, _ in parts):.0f} mm")
