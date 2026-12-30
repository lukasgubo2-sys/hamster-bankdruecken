"""Helpers that collect SolidCraft commands: sketches along the axes, holes, text and the export."""
import json, math, sys
from params import *

C, cnt = [], [0]


def cmd(step, **p):
    C.append({"command": step, "params": p})


def target(op, body):
    return {"operation": op, **({"body_name": body} if op == "new" else {"targets": [body]})}


def sketch(plane, pts, h, name, op, body, start=0.0):
    cnt[0] += 1
    cmd("sketch.create", plane=plane, name=f"S{cnt[0]}_{name}", **({"offset": start} if isinstance(plane, str) else {}))
    cmd("sketch.line", points=[[round(a, 4), round(b, 4)] for a, b in pts], closed=True, infer=False)
    cmd("sketch.finish")
    cmd("solid.extrude", distance=h, name=name, **target(op, body))


def along_x(pts, x0, x1, *a):       # profile (y, z)
    sketch("YZ", pts, x1 - x0, *a, start=x0)


def along_y(pts, y0, y1, *a):       # profile (x, z)
    sketch("XZ", [(x, -z) for x, z in pts], y1 - y0, *a, start=y0)


def along_z(pts, z0, z1, *a):       # profile (x, y)
    sketch("XY", pts, z1 - z0, *a, start=z0)


def cyl(base, axis, h, d, name, op, body):
    cmd("solid.cylinder", base=[round(v, 4) for v in base], axis=axis, height=h, diameter=d, name=name, **target(op, body))


def cut_beyond(origin, n, name, body):      # remove everything on the +n side, n in the y-z plane or along x
    x, y = ([0, 1, 0], [0, 0, n[0]]) if abs(n[0]) > 0.5 else ([1, 0, 0], [0, n[2], -n[1]])
    s = 130
    sketch({"origin": [round(v, 5) for v in origin], "x_dir": x, "y_dir": [round(v, 6) for v in y]}, [(-s, -s), (s, -s), (s, s), (-s, s)], 90, name, "cut", body)


def rrect(x0, x1, y0, y1, r, n=10):
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def text(z, at, txt, h, d, name, op, body):
    cnt[0] += 1
    cmd("sketch.create", plane="XY", offset=z, name=f"S{cnt[0]}_{name}")
    cmd("sketch.text", text=txt, at=at, height=h, bold=True, font="Arial", align="center", vertical_align="middle")
    cmd("sketch.finish")
    cmd("solid.extrude", distance=d, name=name, **target(op, body))


def add(a, b, k=1.0):
    return [p + k * q for p, q in zip(a, b)]


def hole(p, n, depth, name, body, d=DOWEL_HOLE):    # blind hole from the surface point p into direction n
    cyl(add(p, n, -0.5), [round(v, 6) for v in n], depth + 0.5, d, name, "cut", body)


def finish(step):                                   # save, export and write the script
    out, sc, exp = sys.argv[1:4]
    cmd("file.save", path=sc)
    cmd("file.export", path=f"{exp}/{step}")
    for b in [c["params"]["body_name"] for c in C if "body_name" in c["params"]]:
        cmd("file.export", path=f"{exp}/{b}.stl", bodies=[b])
    json.dump(C, open(out, "w"), indent=0)
    print(len(C), "steps")
