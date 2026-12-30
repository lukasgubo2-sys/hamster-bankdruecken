"""Dimensions shared by the SolidCraft scripts (bench, bar, plates, number wheels) and the Blender scripts (hamster), mm.
x along the bar, y from the feet to the head, z up, table at z = 0."""
import math

# ---- bar and plates ----
BAR_D, BAR_FLAT = 8.0, 3.3          # bar diameter, distance from axis to the printed flat
SHAFT, FLANGE_T, FLANGE_D, SLEEVE = 110.0, 3.0, 14.0, 45.0
PLATE_HOLE = 8.4
# weight: diameter, thickness with the raised number, text, text height, distance of the text from the centre
PLATES = {"25": (45, 7.0, "25", 10.0, 13.2), "20": (45, 6.0, "20", 10.0, 13.2), "15": (40, 5.0, "15", 8.5, 12.0), "10": (35, 4.4, "10", 7.5, 10.8),
          "5": (31, 4.0, "5", 7.0, 9.6), "2-5": (27, 3.4, "2,5", 5.5, 8.9), "1-25": (24, 3.0, "1,25", 4.7, 7.9)}
RAISED = 0.6                        # height of the numbers, printed in a second colour
COLLAR_T, COLLAR_D, COLLAR_ID, COLLAR_MOUTH = 5.0, 14.0, 7.9, 6.6
# ---- grip in the arms ----
BAR_Y, BAR_Z = -10.0, 88.0
CLIP_D, CLIP_MOUTH, CLIP_R = 8.3, 6.9, 6.8
ARM_X, ARM_T = 27.0, 9.0          # contact plane at the body, thickness
# ---- hamster lying on the bench ----
BODY_C, BODY_R = (0.0, 0.0, 56.0), (31.0, 36.0, 24.0)
SPLIT_Z, BACK_Z, FEET_Y = 63.0, 34.0, -30.0                 # white belly above, flat back on the bench, plane of the feet
BLEND = 13.0                        # smooth transition between body and head
NECK, NECK_EL = (0.0, 27.0, 65.0), 48.0     # point on the neck plane and elevation of its normal, steep enough to print body and head without supports
FOOT_T = 8.0
# head, in its own axes: x, forwards out of the face, up to the crown
HEAD_C, HEAD_R = (0.0, 43.0, 82.0), (26.0, 25.0, 23.0)
FACE_EL = 33.0                      # elevation of the direction the face looks to
CHEEK, CHEEK_R = (15.0, 14.0, -7.0), 13.0
CAP_EL, CAP_D = -35.0, 18.4         # the white cap points forwards and down; distance of its plane from the head centre
EYE, EYE_D, BROW_U, NOSE_U = (11.0, 5.5), 6.6, 12.5, -2.5
BROW_L, BROW_W, BROW_TILT = 9.0, 2.8, 32.0
EAR_T, EAR_R = 6.0, 9.0
GLUE = 0.12                         # play around inserted parts, each side
# ---- dowels ----
DOWEL_D, DOWEL_HOLE, DOWEL_L, DOWEL_DEPTH = 4.0, 4.25, 9.4, 5.0
# ---- bench and base ----
PAD_Z, PAD_T, TOWEL_R, TOWEL_L = 34.0, 8.0, 11.7, 44.0
BASE_T, BASE_X, BASE_Y = 8.0, 76.0, (-90.0, 70.0)
PEG_D, PEG_H, PEG_XY = 7.8, 41.0, (52.0, 38.0)
# ---- number wheels: ten flat faces, a white shell with cut-out digits on a black core ----
DIAL_Y, DIAL_Z = -64.0, 18.5        # axis of the wheels
W_R, W_SHELL, W_W, W_HUB = 14.46, 1.2, 14.0, 0.4            # axis to face, shell thickness, width, spacer ring
W_PITCH, W_EL = W_W + W_HUB, 36.0   # the face that is read looks up by this angle
W_GAP = 0.12                        # play between core and shell
AXLE_D, AXLE_HOLE, AXLE_FLAT = 5.0, 5.3, 2.1
WHEELS = {"hundreds": ["", "1", "2", "3", "4"] * 2, "digits": list("0123456789"), "half": [",0", ",5"] * 5}
ROW = ["hundreds", "digits", "digits", "half"]              # from left to right, "kg" beside them is fixed
W_CAP = 7.7                         # height of the digits
FR_IN, FR_T, FR_U = 15.9, 2.2, 8.5  # front frame: axis to its inner side, thickness, half height
FR_X, FR_CHEEK, FR_FOOT = 36.4, 2.6, 3.0                    # inner half width, thickness of the sides, depth in the base
WIN_W, WIN_H = 12.4, 10.4
KG_X = FR_X - W_PITCH               # the solid block with the fixed "kg" starts here
KG_T, KG_POCKET, KG_PLAY = 1.2, 1.4, 0.15                   # "kg" sign: thickness, depth of its seat, play on each side
COMB_T, COMB_TOP, COMB_PRE = 0.8, 27.0, 0.1                 # spring comb behind the wheels: thickness, top, preload


def frame_front():                  # y of the frame's vertical front
    e = math.radians(W_EL)
    return DIAL_Y - (FR_IN + FR_T) * math.cos(e) - FR_U * math.sin(e)
