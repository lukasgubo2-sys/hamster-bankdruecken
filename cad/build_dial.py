"""Counter that shows the weight: wheel core, frame, axle and spring comb as a SolidCraft script; the frame is in its assembled position.
The shells with the digits come from build_digits.py.
usage: build_dial.py <out.json> <out.sc> <export folder>
       solidcraft-cli run <out.json>"""
from solid import *

DEC = lambda r: [(r / math.cos(math.pi / 10) * math.cos(math.pi * (2 * i + 1) / 10), r / math.cos(math.pi / 10) * math.sin(math.pi * (2 * i + 1) / 10)) for i in range(10)]

# ---------------- core with a spacer ring on one side
B = "wheel-core"
along_z(DEC(W_R - W_SHELL - W_GAP), 0, W_W, "Core", "new", B)
cyl([0, 0, W_W - 0.5], "Z", W_HUB + 0.5, 10, "Hub", "join", B)
cyl([0, 0, -1], "Z", W_W + 3, AXLE_HOLE, "Bore", "cut", B)

# ---------------- frame: vertical front, sloping plate with four windows, sides with the axle
e = math.radians(W_EL)
N, U = (-math.cos(e), math.sin(e)), (math.sin(e), math.cos(e))
P = lambda d, u: (DIAL_Y + d * N[0] + u * U[0], DIAL_Z + d * N[1] + u * U[1])
B, X1 = "frame", FR_X + FR_CHEEK
yo, z0 = frame_front(), BASE_T - FR_FOOT
yi = yo + FR_T
ui = (yi - DIAL_Y - FR_IN * N[0]) / U[0]
along_x([(yo, z0), P(FR_IN + FR_T, -FR_U), P(FR_IN + FR_T, FR_U), P(FR_IN, FR_U), P(FR_IN, ui), (yi, z0)], -X1, X1, "Front", "new", B)
top = P(FR_IN + FR_T, FR_U)
for s, x in ((-1, (-X1, -FR_X)), (1, (KG_X, X1))):          # thin side on the left, block for the "kg" sign on the right
    along_x([(yo, z0), P(FR_IN + FR_T, -FR_U), top, (DIAL_Y + 3, top[1]), (DIAL_Y + 10, DIAL_Z + 9), (DIAL_Y + 10, z0)], *x, f"Side{s}", "join", B)
for i in range(5):                                          # the fifth is only a seat for the sign
    x, w, h = (i - 2) * W_PITCH, WIN_W / 2, WIN_H / 2
    o = P(FR_IN - 1 if i < 4 else FR_IN + FR_T - KG_POCKET, 0)
    sketch({"origin": [0, round(o[0], 5), round(o[1], 5)], "x_dir": [1, 0, 0], "y_dir": [0, round(U[0], 7), round(U[1], 7)]},
           [(x - w, -h), (x + w, -h), (x + w, h), (x - w, h)], FR_T + 2, f"Window{i}", "cut", B)
cyl([-X1 - 1, DIAL_Y, DIAL_Z], "X", X1 + 1 + KG_X + 4, AXLE_HOLE, "AxleHole", "cut", B)      # open on the left, blind on the right

# ---------------- axle with a flat to print on, spring comb lying flat
B, L = "axle", X1 + KG_X + 3.5
cyl([-L / 2, 60, 0], "X", L, AXLE_D, "Axle", "new", B)
cut_beyond([0, 60, -AXLE_FLAT], (0, 0, -1), "AxleFlat", B)
B, h = "comb", COMB_TOP - (BASE_T - 5)
along_z([(-35.5, 80), (KG_X - 0.9, 80), (KG_X - 0.9, 80 + h), (-35.5, 80 + h)], 0, COMB_T, "Comb", "new", B)
for i in range(3):
    x = (i - 1.5) * W_PITCH
    along_z([(x - 0.9, 80 + 5.5), (x + 0.9, 80 + 5.5), (x + 0.9, 80 + h + 1), (x - 0.9, 80 + h + 1)], -1, COMB_T + 1, f"Slit{i}", "cut", B)

finish("zaehlwerk.step")
