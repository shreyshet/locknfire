"""LockNFire v2 - shared dimensions (mm). Every CAD part imports from here.

Coordinate frame: origin on the pan axis at the underside of the base floor,
+Z up, the pan motor sits on +X.
"""
import math

# ---------------------------------------------------------------- printing
CLEAR = 0.25            # general sliding clearance per side
INSERT_M3_D = 4.0       # hole for M3 brass heat-set insert (M3 x 5.7 OD 4.6 type: 4.0 hole)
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

# lid / bearing plate
LID_T = 4.0                     # general lid thickness
LID_RIBS = 12                   # radial ribs on top of the lid (under the hub's sweep)
LID_RIB_W, LID_RIB_H = 3.0, 6.0
LID_SCREW_R = BASE_OD / 2 - 5.0 # lid screw circle (heat-set inserts in wall bosses)
LID_SCREW_ANGLES = [30, 90, 150, 210, 270, 330]

# ---------------------------------------------------------------- 61814-2RS bearing (70 x 90 x 10)
BRG_ID = 70.0
BRG_OD = 90.0
BRG_W = 10.0
BRG_HOUSING_SHOULDER_D = 85.0   # must be > D1 83.6 and < Da max 86.8 (Schaeffler)
BRG_SHAFT_SHOULDER_D = 75.0     # must be > da min 73.2 and < d1 76.6
BRG_POCKET_D = BRG_OD + 0.3     # printed pocket: slip fit, retained by ring
BRG_HOUSING_OD = 110.0
BRG_RETAINER_T = 3.0
BRG_RETAINER_SCREW_R = 50.0
BRG_RETAINER_SCREWS = 6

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
NEMA_SHAFT_LEN = 24.0           # from mounting face
NEMA_BODY_MAX = 48.0            # bracket fits 34-48 mm long motors

# vertical stack in the base (z from floor underside)
MOTOR_FACE_Z = 55.0             # motor face is pressed against bracket plate underside
BRACKET_PLATE_T = 5.0
GEAR_Z0 = 64.0                  # bottom of gear face
GEAR_Z1 = GEAR_Z0 + GEAR_FACE   # 74
LID_Z = BASE_H                  # 82, underside of lid
BRG_SEAT_Z = LID_Z + 2.0        # bearing sits on a 2 mm ledge in the lid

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
    ("estop_22mm",    180, 40.0, 22.5),   # free channel between UNO Q and perfboard
    ("arm_switch_12", 215, 42.0, 12.2),
    ("dc_jack_11",    100, 40.0, 11.2),
    ("usb_slot",      125, 22.0, (14.0, 8.0)),
]
JACK_SCREW_Z = 30.0             # M3 jack screw that pushes the motor bracket inward

def polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))
