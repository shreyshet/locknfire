"""LockNFire v2 - shared dimensions (mm). Every CAD part imports from here.

Coordinate frame: origin on the pan axis at the underside of the base floor,
+Z up, the pan motor sits on +X.
"""
import math

# ---------------------------------------------------------------- printing
CLEAR = 0.25            # general sliding clearance per side
INSERT_M3_D = 4.0       # hole for M3 brass heat-set insert (Adafruit M3x4 / generic short inserts)
INSERT_M3_DEPTH = 6.0
M3_CLEAR = 3.4
M3_HEAD_D = 6.0
M3_HEAD_H = 3.2

# ---------------------------------------------------------------- base shell
BASE_OD = 200.0         # same footprint as v1, fits a 220 mm bed
BASE_WALL = 3.0
BASE_FLOOR = 3.0
BASE_H = 82.0           # floor underside to top rim (lid sits here)
BASE_INNER_R = BASE_OD / 2 - BASE_WALL

# lid (stationary top of the base)
LID_T = 6.0                     # carries the lazy susan, so thicker than before
LID_SCREW_R = BASE_OD / 2 - 5.0 # lid screw circle (heat-set inserts in wall bosses)
LID_SCREW_ANGLES = [30, 90, 150, 210, 270, 330]
LID_RIB_ANGLES = [60, 120, 180, 240, 300]   # ribs UNDER the lid, kept away from the motor at 0 deg
LID_RIB_W, LID_RIB_H = 3.0, 5.0
LID_RIB_R0, LID_RIB_R1 = 62.0, 90.0

# ---------------------------------------------------------------- 4 in square lazy-susan bearing (thrust)
# Triangle Mfg 4004C / generic 4 in: 101.6 mm square plates, 5/16 in (7.93 mm) assembled height,
# ~56.7 mm centre opening.  MEASURE YOURS and edit these three numbers before printing.
LS_SIZE = 101.6
LS_H = 7.93
LS_ID = 56.7
LS_POCKET = LS_SIZE + 0.8       # square pocket in lid (top) and deck (underside)
LS_POCKET_D = 1.5               # pocket depth, each side

# ---------------------------------------------------------------- centre pivot (radial location + hold-down)
# M8 x 90 bolt, head trapped under the floor, printed column, 608ZZ in the ring-gear web.
B608_ID, B608_OD, B608_W = 8.0, 22.0, 7.0
B608_POCKET_D = 22.1
B608_INNER_LAND_D = 11.5        # column step contacts the inner ring only (608 inner ring OD ~12.1)
B608_OUTER_LEDGE_ID = 17.0      # web ledge contacts the outer ring only (608 outer ring ID ~19)
PIVOT_PRELOAD = 0.5             # column step sits this far below the outer-ring ledge -> nut pulls hub down
COLUMN_D = 16.0
M8_CLEAR = 8.4
M8_HEAD_AF = 13.0               # hex head across flats
M8_HEAD_H = 5.5
FLOOR_BOSS_T = 9.0              # floor thickened at the centre to hold the bolt head

# ---------------------------------------------------------------- rotating hub (ring gear + tube) and deck
HUB_TUBE_OD = 52.0              # passes the lazy susan's 56.7 mm opening with 2.35 mm clearance
HUB_TUBE_ID = 42.0
HUB_BOSS_OD = 28.0              # 608 boss in the centre of the ring-gear web
HUB_SPOKES = [90, 210, 330]     # web spokes (and deck-screw lugs) angles
HUB_SPOKE_W = 10.0
HUB_WINDOW_R0, HUB_WINDOW_R1 = 15.5, 48.0   # cable windows through the web between spokes
HUB_LUG_R = 19.5                # deck screws into inserts in lugs inside the tube top
DECK_OD = 190.0
DECK_T = 6.0
DECK_INSERT_R = 70.0            # generic M3 insert ring for the yoke (next step)
DECK_INSERT_ANGLES = [0, 45, 90, 135, 180, 225, 270, 315]

# ---------------------------------------------------------------- pan homing switch
# KW12-style micro switch, 20 x 6.4 x 10 mm, two 2.3 mm holes 9.5 mm apart, lying flat on a post
ENDSTOP_ANGLE = 180.0
ENDSTOP_R = 31.0
HOME_TAB_ANGLE = 90.0           # tab under this web spoke trips the switch
HOME_TAB_R0, HOME_TAB_R1 = 27.0, 35.0

# ---------------------------------------------------------------- pan gears (printed herringbone)
GEAR_MODULE = 1.25
PINION_TEETH = 15
RING_TEETH = 90                 # 6:1
GEAR_PRESSURE_ANGLE = 20.0
GEAR_HELIX = 25.0               # herringbone helix angle, deg
GEAR_FACE = 10.0                # face width
GEAR_BACKLASH = 0.10            # total tooth thinning (mm at pitch circle), take-up via jack screw
PAN_RATIO = RING_TEETH / PINION_TEETH
PAN_CENTRE = GEAR_MODULE * (PINION_TEETH + RING_TEETH) / 2      # 65.625
PAN_SLOT = 2.5                  # +/- radial adjustment of the motor bracket

# ---------------------------------------------------------------- NEMA 17
NEMA_W = 42.3
NEMA_HOLE_PITCH = 31.0
NEMA_BOSS_D = 22.0
NEMA_BOSS_H = 2.0
NEMA_SHAFT_D = 5.0
NEMA_SHAFT_FLAT = 4.5           # D-flat depth (across flat)
NEMA_SHAFT_LEN = 23.5           # from mounting face (STEPPERONLINE 17HE15-1504S: 23.5 mm, D-cut 20 mm)
NEMA_BODY_MAX = 48.0            # bracket fits 34-48 mm long motors

# vertical stack in the base (z from floor underside)
MOTOR_FACE_Z = 55.0             # motor face is pressed against bracket plate underside
BRACKET_PLATE_T = 5.0
GEAR_Z0 = 70.0                  # bottom of gear face: pinion hub starts 9 mm above the motor face,
                                # where a NEMA 17 shaft's D-flat begins (flat ~15 mm long from the tip)
GEAR_Z1 = GEAR_Z0 + GEAR_FACE   # 74
LID_Z = BASE_H                  # 82, underside of lid
LID_TOP = LID_Z + LID_T         # 88
LS_Z0 = LID_TOP - LS_POCKET_D   # 86.5  lazy-susan bottom face
LS_Z1 = LS_Z0 + LS_H            # 94.43 lazy-susan top face = deck pocket ceiling
DECK_Z0 = LS_Z1 - LS_POCKET_D   # 92.93 deck underside
DECK_Z1 = DECK_Z0 + DECK_T      # 98.93 deck top
# 608 in the ring-gear web: ledge 64-66, bearing 66-73, web top 74
B608_LEDGE_T = 2.0
B608_Z0 = GEAR_Z0 + B608_LEDGE_T                    # 66 outer ring bottom
COLUMN_STEP_TOP = B608_Z0 - PIVOT_PRELOAD           # 65.5 inner ring is clamped here
COLUMN_BODY_TOP = GEAR_Z0 - 1.0                     # 1 mm below the web
HOME_TAB_Z0 = GEAR_Z0 - 3.2                         # homing tab hangs 3.2 mm below the web

# ---------------------------------------------------------------- electronics
# Arduino UNO / UNO Q hole pattern (board origin = lower-left corner, USB edge on the left)
UNO_W, UNO_H = 68.58, 53.34
UNO_HOLES = [(13.97, 2.54), (15.24, 50.80), (66.04, 7.62), (66.04, 35.56)]
UNO_ORIGIN = (-44.0, 18.0)      # board lower-left corner in base XY

# 7 x 9 cm perfboard for ESP32 DevKitC + 2x TMC2209 + buck (measure yours!)
PERF_W, PERF_H = 90.0, 70.0
PERF_HOLE_INSET = 2.5           # hole centre from board edge -> 85 x 65 pattern
PERF_ORIGIN = (-50.0, -80.0)

STANDOFF_H = 6.0
STANDOFF_OD = 7.0

# side-wall panel cut-outs: (name, angle deg, z centre, diameter or (w,h))
PANEL = [
    ("arm_switch_12", 215, 42.0, 12.2),  # 12 mm-bushing toggle rated >= 5 A DC (also the kill switch)
    ("dc_jack_11",    100, 40.0, 11.2),
    ("usb_slot",      125, 22.0, (14.0, 8.0)),
]
JACK_SCREW_Z = 30.0             # M3 jack screw that pushes the motor bracket inward

def polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))
