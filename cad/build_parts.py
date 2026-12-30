"""Bench, towel, base, bar, plates, collar and dowel as a SolidCraft script.
Bench, towel, base and bar are in their assembled position; plates, dowel and collar lie flat in a row in front (y < -110).
usage: build_parts.py <out.json> <out.sc> <export folder>
       solidcraft-cli run <out.json>"""
from solid import *

# ---------------- bench, prints upside down; towel roll under the head
B = "bench"
along_z(rrect(-24, 24, -40, 66, 8), PAD_Z - PAD_T, PAD_Z, "Pad", "new", B)
LEGS = (-26.0, 48.0)
for i, y in enumerate(LEGS):
    along_z(rrect(-16, 16, y - 4, y + 4, 2), BASE_T - 3, PAD_Z - PAD_T + 0.5, f"Leg{i}", "join", B)
for s in (-1, 1):
    hole([0, s * 9, PAD_Z], [0, 0, -1], DOWEL_DEPTH, f"PadPin{s}", B)
tz = PAD_Z + TOWEL_R - 0.8
cyl([-TOWEL_L / 2, 50, tz], "X", TOWEL_L, 2 * TOWEL_R, "Towel", "new", "towel")
cut_beyond([0, 50, PAD_Z], (0, 0, -1), "TowelFlat", "towel")

# ---------------- base with pegs for spare plates, bench slots and the bed of the number wheels
B = "base"
along_z(rrect(-BASE_X, BASE_X, *BASE_Y, 12), 0, BASE_T, "Base", "new", B)
for s in (-1, 1):
    cyl([s * PEG_XY[0], PEG_XY[1], BASE_T - 0.5], "Z", PEG_H + 0.5, PEG_D, f"Peg{s}", "join", B)
for i, y in enumerate(LEGS):
    along_z(rrect(-16.2, 16.2, y - 4.2, y + 4.2, 2), BASE_T - 3.2, BASE_T + 1, f"LegSlot{i}", "cut", B)


def box(x0, x1, y0, y1, z0, name):
    along_z([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, BASE_T + 1, name, "cut", B)


g = 0.2
box(-FR_X, KG_X, DIAL_Y - 12, DIAL_Y + 12, 2.5, "WheelBed")
y0 = frame_front() - g
box(-FR_X - FR_CHEEK - g, FR_X + FR_CHEEK + g, y0, y0 + FR_T + 2 * g, BASE_T - FR_FOOT - g, "FrameSlot")
for s, x in ((-1, (-FR_X - FR_CHEEK - g, -FR_X + g)), (1, (KG_X - g, FR_X + FR_CHEEK + g))):
    box(*x, y0, DIAL_Y + 10 + g, BASE_T - FR_FOOT - g, f"SideSlot{s}")
y = DIAL_Y + W_R - COMB_PRE
box(-35.7, KG_X - 0.7, y - 0.05, y + COMB_T + 0.2, BASE_T - 5.2, "CombSlot")

# ---------------- bar, prints on its flat
B = "bar"
L = SHAFT / 2 + FLANGE_T + SLEEVE
cyl([-L, BAR_Y, BAR_Z], "X", 2 * L, BAR_D, "Bar", "new", B)
for s in (-1, 1):
    x = SHAFT / 2 if s > 0 else -SHAFT / 2 - FLANGE_T
    cyl([x, BAR_Y, BAR_Z], "X", FLANGE_T, FLANGE_D, f"Flange{s}", "join", B)
cut_beyond([0, BAR_Y, BAR_Z - BAR_FLAT], (0, 0, -1), "BarFlat", B)

# ---------------- plates, lying flat in a row
x = -130.0
for k, (d, h, txt, th, tc) in PLATES.items():
    b = f"plate-{k}kg"
    x += d / 2
    y, h = -140.0, h - RAISED
    cyl([x, y, 0], "Z", h, d, f"Pl{k}", "new", b)
    cmd("solid.chamfer", edges=[[x + d / 2, y, h], [x + d / 2, y, 0]], distance=0.5, body=b, name=f"PlEdge{k}")
    text(h - 0.2, [x, y + tc], txt, th, RAISED + 0.2, f"PlText{k}", "join", b)
    text(h - 0.2, [x, y - tc], "kg", th * 0.72, RAISED + 0.2, f"PlUnit{k}", "join", b)
    cyl([x, y, -1], "Z", h + 2, PLATE_HOLE, f"PlHole{k}", "cut", b)
    x += d / 2 + 5

# ---------------- collar, dowel
x += 10
cyl([x, -140, 0], "Z", COLLAR_T, COLLAR_D, "Collar", "new", "collar")
r, m = COLLAR_ID / 2, COLLAR_MOUTH / 2
a0 = math.asin(m / r)
pts = [(x + r * math.sin(a), -140 + r * math.cos(a)) for a in [a0 + (2 * math.pi - 2 * a0) * i / 48 for i in range(49)]]
pts += [(x - m, -140 + 5.4), (x - m - 1.6, -140 + 7.5), (x + m + 1.6, -140 + 7.5), (x + m, -140 + 5.4)]
along_z(pts, -1, COLLAR_T + 1, "CollarMouth", "cut", "collar")
x += 20
cyl([x, -140, 0], "Z", DOWEL_L, DOWEL_D, "Dowel", "new", "dowel")
cmd("solid.chamfer", edges=[[x + DOWEL_D / 2, -140, DOWEL_L], [x + DOWEL_D / 2, -140, 0]], distance=0.5, body="dowel", name="DowelEdge")

finish("hantel-bank-sockel.step")
