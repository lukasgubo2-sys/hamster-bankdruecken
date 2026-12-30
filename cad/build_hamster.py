"""Organic parts of the bench-pressing hamster, built from distance fields and cut flat for printing.
Also writes hamster.json with the colour and the print direction of every part.
usage: blender -b --factory-startup -P build_hamster.py -- <output folder>"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
HC = V(HEAD_C)
el = math.radians(FACE_EL)
F = V((0, -math.cos(el), math.sin(el)))             # direction the face looks to
U = V((0, F.z, -F.y))                               # crown direction
W = lambda x, f, u: HC + X * x + F * f + U * u      # head axes to world
local = lambda p: (p[0], (p[1] - HC.y) * F.y + (p[2] - HC.z) * F.z, (p[1] - HC.y) * U.y + (p[2] - HC.z) * U.z)
NK = V((0, math.cos(math.radians(NECK_EL)), math.sin(math.radians(NECK_EL))))      # neck plane
NECK_O = V(NECK)
NT = V((0, NK.z, -NK.y))                            # in the neck plane, towards the back
c = math.radians(CAP_EL)
CAP = F * math.cos(c) + U * math.sin(c)             # direction of the white face cap
CAP_U = U * math.cos(c) - F * math.sin(c)
CAP_O = HC + CAP * CAP_D
info = {}


def done(ob, name, color, down):
    save(ob, name)
    info[name] = {"color": color, "down": [round(v, 6) for v in down]}


# ---------------- body, head and cheeks as one soft shape
def plain(p):
    q = local(p)
    head = ellipsoid(q, (0, 0, 0), HEAD_R)
    for s in (-1, 1):
        head = smin(head, np.sqrt((q[0] - s * CHEEK[0]) ** 2 + (q[1] - CHEEK[1]) ** 2 + (q[2] - CHEEK[2]) ** 2) - CHEEK_R, 7.0)
    return smin(ellipsoid(p, BODY_C, BODY_R), head, BLEND)


at = lambda q: float(plain([np.float64(v) for v in q]))


def front(x, u):                                    # point and outward normal on the face
    a, b = 0.0, 60.0
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if at(W(x, m, u)) < 0 else (a, m)
    p, e = W(x, a, u), 0.05
    return p, V([at(p + d * e) - at(p - d * e) for d in (X, Y, Z)]).normalized()


def polyline(pts, n=6):
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for a, b in zip(pts, pts[1:]) for i in range(n + 1)]


MOUTH = [polyline([(0, -5), (0, -8.8)])] + [polyline([(0, -8.8), (s * 1.8, -10.4), (s * 4.2, -10.8), (s * 6.4, -9.6), (s * 7.6, -7.6)]) for s in (-1, 1)]
MOUTH = [[front(*q)[0] for q in line] for line in MOUTH]


def hamster(p):
    d, l = plain(p), local(p)
    near = (np.abs(p[0]) < 10) & (l[1] > 14) & (l[2] > -13.5) & (l[2] < -3)
    q = [a[near] for a in p]
    g = np.full(q[0].shape, 9.0)
    for line in MOUTH:
        for a, b in zip(line, line[1:]):
            ab = b - a
            if ab.length > 1e-6:
                t = np.clip(sum((q[i] - a[i]) * ab[i] for i in range(3)) / ab.length_squared, 0, 1)
                g = np.minimum(g, np.sqrt(sum((q[i] - a[i] - t * ab[i]) ** 2 for i in range(3))) - 0.85)
    d[near] = np.maximum(d[near], -g)
    return d


whole = mesh("whole", hamster, (-36, -40, 28), (36, 74, 114), 0.45)

# ---------------- outlines of arms (y, z) and feet (x, z); both sit in pockets of the body
ARM_PINS = [(4.0, 50.5), (-2.0, 58.5)]
arm2 = lambda y, z: cone2((y, z), (3, 53.5), 10.0, (BAR_Y, BAR_Z), CLIP_R)


def foot2(x, z, s):                                 # foot with three soft toes
    ox, d = s * 12.0, None
    for dx, zt, r in ((-6.4, 62.0, 3.9), (0, 65.0, 4.3), (6.4, 62.0, 3.9)):
        k = cone2((x, z), (ox, 47.0), 6.6, (ox + dx, zt), r)
        d = k if d is None else smin(d, k, 1.5)
    return d


def outline(d2, o, play=0.25):
    pts = []
    for i in range(120):
        w, a, b = 2 * math.pi * i / 120, 0.0, 60.0
        for _ in range(30):
            m = (a + b) / 2
            a, b = (m, b) if float(d2(np.float64(o[0] + m * math.cos(w)), np.float64(o[1] + m * math.sin(w)))) < play else (a, m)
        pts.append((o[0] + a * math.cos(w), o[1] + a * math.sin(w)))
    return pts


def limbs(ob):
    for s in (-1, 1):
        boolean(ob, prism(outline(arm2, (3.0, 60.0)), 20, Matrix(((0, 0, s, s * ARM_X), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))), "DIFFERENCE")
        boolean(ob, prism(outline(lambda a, b: foot2(a, b, s), (12.0 * s, 50.0)), 20, Matrix(((1, 0, 0, 0), (0, 0, -1, FEET_Y), (0, 1, 0, 0), (0, 0, 0, 1)))), "DIFFERENCE")


NECK_PINS = [NECK_O + NT * 6 + X * s * 8 for s in (-1, 1)]
for p in NECK_PINS:                                 # both ends of the neck dowels must stay inside the figure
    print("INFO neck dowel ends below the surface by", [round(-at(p + NK * k * DOWEL_DEPTH + NT * 2.2 * t), 1) for k in (-1, 1) for t in (-1, 1)])

# ---------------- body: brown back and white belly, both print on the split plane
for name, color, keep in (("body-brown", "brown", -1), ("belly-white", "white", 1)):
    ob = copy_of(whole)
    cut(ob, NECK_O, NK)
    cut(ob, (0, 0, SPLIT_Z), -keep * Z)
    limbs(ob)
    for s in (-1, 1):
        hole(ob, (s * 12, -4, SPLIT_Z), keep * Z, DOWEL_DEPTH)
    for p in NECK_PINS:
        hole(ob, p, -NK, DOWEL_DEPTH)
    if keep < 0:
        cut(ob, (0, 0, BACK_Z), -Z)
        for s in (-1, 1):
            hole(ob, (0, s * 9, BACK_Z), Z, DOWEL_DEPTH)
            hole(ob, (s * 9.5, FEET_Y, 54), Y, DOWEL_DEPTH)
            for y, z in ARM_PINS:
                hole(ob, (s * ARM_X, y, z), -s * X, DOWEL_DEPTH)
    done(ob, name, color, -keep * Z)

# ---------------- head: brown back and white face cap, both print on the cap plane
EAR = (0.66 * 28.5, 0.751 * 28.5)
EAR_F = -5.0                                        # flat back of the ears
eyes = {s: front(s * EYE[0], EYE[1]) for s in (-1, 1)}
brows = {s: front(s * EYE[0], BROW_U) for s in (-1, 1)}
nose = front(0, NOSE_U)
EYE_IN, BROW_IN, NOSE_IN = 3.5, 2.6, 2.0


def on_surface(pn, depth, tilt=0.0):                # frame below the surface, x to the right, z outwards
    p, n = pn
    x = (X - n * X.dot(n)).normalized()
    return frame(p - n * depth, n, x * math.cos(tilt) + n.cross(x) * math.sin(tilt))


TILT = math.radians(BROW_TILT)
side = 1 if on_surface(eyes[1], 0).to_3x3().col[1].dot(U) > 0 else -1
for name, color, keep in (("head-brown", "brown", -1), ("face-white", "white", 1)):
    ob = copy_of(whole)
    cut(ob, NECK_O, -NK)
    cut(ob, CAP_O, -keep * CAP)
    for s in (-1, 1):
        hole(ob, CAP_O + CAP_U * 5 + X * s * 9, keep * CAP, 4.7)
        if keep < 0:
            boolean(ob, prism(circle(EAR_R + 0.2, 96), EAR_T + 0.4, frame(W(s * EAR[0], EAR_F - 0.2, EAR[1]), F)), "DIFFERENCE")
            boolean(ob, prism(circle(EYE_D / 2 + GLUE), 12, on_surface(eyes[s], EYE_IN)), "DIFFERENCE")
            boolean(ob, prism(slot(BROW_W, BROW_L, GLUE), 12, on_surface(brows[s], BROW_IN, s * side * TILT)), "DIFFERENCE")
    for p in NECK_PINS:
        hole(ob, p, NK, DOWEL_DEPTH)
    if keep > 0:
        boolean(ob, prism([((4.0 + GLUE) * a, (2.6 + GLUE) * b) for a, b in circle(1)], 12, on_surface(nose, NOSE_IN)), "DIFFERENCE")
    done(ob, name, color, -keep * CAP)

# ---------------- eyes, brows, nose
bar2 = lambda p: np.hypot(np.maximum(np.abs(p[0]) - (BROW_L - BROW_W) / 2, 0), p[1]) - BROW_W / 2
for s, k in ((-1, "left"), (1, "right")):
    done(button(lambda p: np.hypot(p[0], p[1]) - EYE_D / 2, 2.4, EYE_IN + 1.9, "e", on_surface(eyes[s], EYE_IN)), f"eye-{k}", "black", -eyes[s][1])
    done(button(bar2, 1.0, BROW_IN + 1.8, "b", on_surface(brows[s], BROW_IN, s * side * TILT)), f"brow-{k}", "black", -brows[s][1])
done(button(lambda p: ellipsoid((p[0], p[1]), (0, 0), (4.0, 2.6)), 2.0, NOSE_IN + 2.6, "n", on_surface(nose, NOSE_IN)), "nose", "pink", -nose[1])

# ---------------- ears with a pink inlay, print on their flat back
for s, k in ((-1, "left"), (1, "right")):
    m = frame(W(s * EAR[0], EAR_F, EAR[1]), F, X)
    ob = mesh("ear", lambda p: rounded(np.hypot(p[0], p[1]) - EAR_R, p[2], EAR_T, 2.2), (-11, -11, -8), (11, 11, 8), 0.25)
    cut(ob, (0, 0, 0), -Z)
    boolean(ob, prism(circle(5.0 + GLUE), 5, frame((s * 0.6, 0.8, EAR_T - 1.4), Z)), "DIFFERENCE")
    ob.data.transform(m)
    done(ob, f"ear-{k}", "brown", -F)
    done(button(lambda p: np.hypot(p[0], p[1]) - 5.0, 0.6, 1.6, "i", m @ Matrix.Translation((s * 0.6, 0.8, EAR_T - 1.4))), f"earinlay-{k}", "pink", -F)

# ---------------- arms with the clip for the bar; feet with pads on the soles
for s, k in ((-1, "left"), (1, "right")):
    x = sorted((s * (ARM_X - 5), s * (ARM_X + ARM_T + 2)))
    ob = mesh("a", grip(arm2, (BAR_Y, BAR_Z), s, ARM_X), (x[0], -24, 38), (x[1], 20, 100), 0.25)
    cut(ob, (s * ARM_X, 0, 60), -s * X)
    for y, z in ARM_PINS:
        hole(ob, (s * ARM_X, y, z), s * X, DOWEL_DEPTH)
    done(ob, f"arm-{k}", "brown", -s * X)

    def foot(p):
        d, ox = rounded(foot2(p[0], p[2], s), p[1] - FEET_Y, FOOT_T, 3.0), s * 12.0
        for dx, z, a, b in ((0, 48.0, 4.6, 4.0), (-6.4, 62.0, 2.1, 2.3), (0, 64.6, 2.3, 2.5), (6.4, 62.0, 2.1, 2.3)):
            d = np.minimum(d, ellipsoid(p, (ox + dx, FEET_Y - FOOT_T, z), (a, 1.1, b)))
        return d
    ob = mesh("f", foot, (s * 12 - 14, FEET_Y - 11, 37), (s * 12 + 14, FEET_Y + 11, 73), 0.25)
    cut(ob, (0, FEET_Y, 56), Y)
    hole(ob, (s * 9.5, FEET_Y, 54), -Y, DOWEL_DEPTH)
    done(ob, f"foot-{k}", "pink", Y)


json.dump(info, open(f"{OUT}/hamster.json", "w"), indent=1)
