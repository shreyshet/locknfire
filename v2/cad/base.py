"""LockNFire v2 - BASE assembly (stationary part of the pan axis).

Parts (print each on its own):
  base_tub          - 200 mm shell: floor, wall, electronics standoffs, panel cut-outs,
                      lid-screw bosses, floor slots + jack-screw boss for the motor bracket
  base_lid          - top plate with the 61814 bearing housing and 85 mm pass-through
  bearing_retainer  - clamps the bearing outer ring from above (6x M3)
  pan_motor_bracket - holds the pan NEMA 17 face-up; slides radially to set gear mesh
  pan_pinion        - 15T m1.25 herringbone, 5 mm D-bore + M3 set screw
Reference only (belongs to the turntable hub, next step):
  ref_ring_gear     - 90T ring gear envelope, used for clearance checks and renders
"""
import math
import cadquery as cq
from params import *
from gears import herringbone, outside_radius


def _cyl(d, h, x=0, y=0, z=0):
    return cq.Workplane("XY").workplane(offset=z).center(x, y).circle(d / 2).extrude(h)


# ------------------------------------------------------------------ tub
def base_tub():
    r = BASE_OD / 2
    tub = _cyl(BASE_OD, BASE_H).cut(_cyl(BASE_OD - 2 * BASE_WALL, BASE_H, z=BASE_FLOOR))

    # lid-screw bosses (inside the wall), heat-set inserts from the top
    for a in LID_SCREW_ANGLES:
        x, y = polar(LID_SCREW_R, a)
        boss = _cyl(9.0, BASE_H - BASE_FLOOR, x, y, BASE_FLOOR)
        tub = tub.union(boss)
        tub = tub.cut(_cyl(INSERT_M3_D, INSERT_M3_DEPTH + 1, x, y, BASE_H - INSERT_M3_DEPTH))
    # trim bosses so nothing pokes outside the shell
    tub = tub.intersect(_cyl(BASE_OD, BASE_H))

    # electronics standoffs (insert holes from the top)
    def standoffs(origin, holes):
        nonlocal tub
        for hx, hy in holes:
            x, y = origin[0] + hx, origin[1] + hy
            tub = tub.union(_cyl(STANDOFF_OD, STANDOFF_H, x, y, BASE_FLOOR))
            tub = tub.cut(_cyl(INSERT_M3_D, STANDOFF_H, x, y, BASE_FLOOR + 1.0))
    standoffs(UNO_ORIGIN, UNO_HOLES)
    i = PERF_HOLE_INSET
    standoffs(PERF_ORIGIN, [(i, i), (PERF_W - i, i), (i, PERF_H - i), (PERF_W - i, PERF_H - i)])

    # motor bracket floor slots (2 per foot, radial), counterbored from below
    for sy in (-1, 1):
        for dx in (-14.0, 14.0):
            x, y = PAN_CENTRE + dx, sy * 27.0
            slot = (cq.Workplane("XY").center(x, y).slot2D(M3_CLEAR + 2 * PAN_SLOT, M3_CLEAR, 0)
                    .extrude(BASE_FLOOR))
            cb = (cq.Workplane("XY").center(x, y).slot2D(M3_HEAD_D + 0.5 + 2 * PAN_SLOT, M3_HEAD_D + 0.5, 0)
                  .extrude(1.5))
            tub = tub.cut(slot).cut(cb)

    # jack-screw boss at 0 deg: M3 heat-set insert pressed in from OUTSIDE, screw tip pushes the
    # bracket back wall inward (toward the ring gear) to take out backlash.
    jz = JACK_SCREW_Z
    back_max = PAN_CENTRE + NEMA_W / 2 + 0.5 + 4.0 + PAN_SLOT      # bracket back face at max outward
    x_in = back_max + 0.5
    boss = (cq.Workplane("YZ").workplane(offset=x_in).center(0, jz)
            .rect(12, 12).extrude(r - x_in))
    tub = tub.union(boss.intersect(_cyl(BASE_OD, BASE_H)))
    tub = tub.cut(cq.Workplane("YZ").workplane(offset=x_in - 1).center(0, jz)
                  .circle(INSERT_M3_D / 2).extrude(r - x_in + 2))

    # panel cut-outs
    for name, ang, z, size in PANEL:
        wp = (cq.Workplane("XY").transformed(rotate=(0, 0, ang))
              .transformed(offset=(r - BASE_WALL - 2, 0, z), rotate=(0, 90, 0)))
        if isinstance(size, tuple):
            cut = wp.rect(size[1], size[0]).extrude(BASE_WALL + 4)
        else:
            cut = wp.circle(size / 2).extrude(BASE_WALL + 4)
        tub = tub.cut(cut)

    # rubber-foot recesses + 3 mounting holes in the floor
    for a in (45, 135, 225, 315):
        x, y = polar(88, a)
        tub = tub.cut(_cyl(12.5, 1.0, x, y))
    for a in (90, 210, 330):
        x, y = polar(85, a)
        tub = tub.cut(_cyl(5.5, BASE_FLOOR, x, y))
    return tub


# ------------------------------------------------------------------ lid with bearing housing
def base_lid():
    z0 = LID_Z
    lid = _cyl(BASE_OD, LID_T, z=z0)
    h_top = BRG_SEAT_Z + BRG_W                     # housing top = bearing top face
    lid = lid.union(_cyl(BRG_HOUSING_OD, h_top - z0, z=z0))
    # bearing pocket + 2 mm ledge with 85 mm opening (contacts outer ring only)
    lid = lid.cut(_cyl(BRG_POCKET_D, BRG_W + 1, z=BRG_SEAT_Z))
    lid = lid.cut(_cyl(BRG_HOUSING_SHOULDER_D, h_top - z0 + 1, z=z0 - 0.5))
    # retainer inserts
    for k in range(BRG_RETAINER_SCREWS):
        x, y = polar(BRG_RETAINER_SCREW_R, 360 / BRG_RETAINER_SCREWS * k + 15)
        lid = lid.cut(_cyl(INSERT_M3_D, INSERT_M3_DEPTH, x, y, h_top - INSERT_M3_DEPTH))
    # lid screws, countersunk-ish counterbore from top
    for a in LID_SCREW_ANGLES:
        x, y = polar(LID_SCREW_R, a)
        lid = lid.cut(_cyl(M3_CLEAR, LID_T, x, y, z0))
        lid = lid.cut(_cyl(M3_HEAD_D + 0.4, 1.6, x, y, z0 + LID_T - 1.6))
    # radial stiffening ribs on TOP (underneath would hit the bracket); top stays below the
    # retainer top (97) so the rotating deck clears them
    for k in range(LID_RIBS):
        a = 360 / LID_RIBS * k
        rib = (cq.Workplane("XY").workplane(offset=z0 + LID_T)
               .transformed(rotate=(0, 0, a)).center((BRG_HOUSING_OD / 2 + BASE_OD / 2 - 8) / 2, 0)
               .rect(BASE_OD / 2 - 8 - BRG_HOUSING_OD / 2 + 1, LID_RIB_W).extrude(LID_RIB_H))
        lid = lid.union(rib)
    for a in LID_SCREW_ANGLES:      # keep screw heads reachable
        x, y = polar(LID_SCREW_R, a)
        lid = lid.cut(_cyl(M3_HEAD_D + 2, LID_RIB_H + 1, x, y, z0 + LID_T))
    return lid


def bearing_retainer():
    z0 = BRG_SEAT_Z + BRG_W
    ring = _cyl(BRG_HOUSING_OD, BRG_RETAINER_T, z=z0).cut(
        _cyl(BRG_HOUSING_SHOULDER_D, BRG_RETAINER_T, z=z0))
    for k in range(BRG_RETAINER_SCREWS):
        x, y = polar(BRG_RETAINER_SCREW_R, 360 / BRG_RETAINER_SCREWS * k + 15)
        ring = ring.cut(_cyl(M3_CLEAR, BRG_RETAINER_T, x, y, z0))
    return ring


# ------------------------------------------------------------------ pan motor bracket
def pan_motor_bracket():
    cx = PAN_CENTRE
    pt = BRACKET_PLATE_T
    wall = 4.0
    half_in = NEMA_W / 2 + 0.5                       # inner half-width (motor slides in from the hub side)
    half_out = half_in + wall
    zf = BASE_FLOOR                                  # feet rest on the floor
    zt = MOTOR_FACE_Z                                # plate underside = motor face
    # top plate, outer corners chamfered to clear the round wall
    plate = (cq.Workplane("XY").workplane(offset=zt).center(cx, 0)
             .rect(2 * half_out, 2 * half_out).extrude(pt))
    plate = plate.cut(_cyl(NEMA_BOSS_D + 1.0, pt, cx, 0, zt))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * NEMA_HOLE_PITCH / 2, sy * NEMA_HOLE_PITCH / 2
            plate = plate.cut(_cyl(M3_CLEAR, pt, x, y, zt))
    # two side walls + outer back wall (jack screw pushes here); hub side left open
    side_len = 2 * half_out
    walls = cq.Workplane("XY")
    for sy in (-1, 1):
        w = (cq.Workplane("XY").workplane(offset=zf).center(cx, sy * (half_in + wall / 2))
             .rect(side_len, wall).extrude(zt - zf))
        walls = walls.union(w)
    back = (cq.Workplane("XY").workplane(offset=zf).center(cx + half_in + wall / 2, 0)
            .rect(wall, 2 * half_out).extrude(zt - zf))
    body = plate.union(walls).union(back)
    # round the outer corners to the wall curve so the bracket can slide outward by PAN_SLOT
    body = body.intersect(_cyl(2 * (BASE_INNER_R - PAN_SLOT - 1.0), BASE_H))
    # feet with insert holes (screws come up through the floor slots)
    for sy in (-1, 1):
        foot = (cq.Workplane("XY").workplane(offset=zf).center(cx, sy * 27.0)
                .rect(40.0, 8.0).extrude(8.0))
        body = body.union(foot)
        for dx in (-14.0, 14.0):
            body = body.cut(_cyl(INSERT_M3_D, INSERT_M3_DEPTH, cx + dx, sy * 27.0, zf))
    # cable window in the back wall for the motor connector
    body = body.cut(cq.Workplane("XY").workplane(offset=zf + 5).center(cx + half_in + wall / 2, 0)
                    .rect(wall + 2, 18).extrude(12))
    return body


# ------------------------------------------------------------------ gears
def pan_pinion():
    g = herringbone(GEAR_MODULE, PINION_TEETH, GEAR_FACE, GEAR_HELIX, GEAR_BACKLASH / 2, handed=-1)
    # hub below the teeth for the set screw
    hub_h = 6.0
    g = g.translate((0, 0, hub_h)).union(_cyl(14.0, hub_h))
    total = hub_h + GEAR_FACE
    bore = _cyl(NEMA_SHAFT_D + 0.2, total)
    flat = (cq.Workplane("XY").center(NEMA_SHAFT_D / 2 + 2 - (NEMA_SHAFT_D - NEMA_SHAFT_FLAT), 0)
            .rect(4, 8).extrude(total))
    g = g.cut(bore.cut(flat))
    # M3 set screw on the flat + nut trap
    g = g.cut(cq.Workplane("YZ").center(0, hub_h / 2).circle(M3_CLEAR / 2).extrude(8))
    g = g.cut(cq.Workplane("XY").workplane(offset=0).center(4.2, 0).rect(2.8, 5.9).extrude(hub_h / 2 + 3.0))
    # place on the motor shaft in assembly coordinates
    return g.translate((PAN_CENTRE, 0, GEAR_Z0 - hub_h))


def ref_ring_gear():
    g = herringbone(GEAR_MODULE, RING_TEETH, GEAR_FACE, GEAR_HELIX, GEAR_BACKLASH / 2, handed=1)
    g = g.cut(_cyl(BRG_SHAFT_SHOULDER_D - 10, GEAR_FACE))
    # rotate half a pitch so ring tooth faces a pinion gap at +X (odd pinion count => gap already)
    return g.translate((0, 0, GEAR_Z0))


def nema17_ref(length=40.0):
    body = (cq.Workplane("XY").workplane(offset=MOTOR_FACE_Z - length).center(PAN_CENTRE, 0)
            .rect(NEMA_W, NEMA_W).extrude(length).edges("|Z").chamfer(4.0))
    boss = _cyl(NEMA_BOSS_D, NEMA_BOSS_H, PAN_CENTRE, 0, MOTOR_FACE_Z)
    shaft = _cyl(NEMA_SHAFT_D, NEMA_SHAFT_LEN, PAN_CENTRE, 0, MOTOR_FACE_Z)
    return body.union(boss).union(shaft)


PARTS = {
    "base_tub": base_tub,
    "base_lid": base_lid,
    "bearing_retainer": bearing_retainer,
    "pan_motor_bracket": pan_motor_bracket,
    "pan_pinion": pan_pinion,
}
REFS = {
    "ref_ring_gear": ref_ring_gear,
    "ref_nema17_48mm": lambda: nema17_ref(48.0),
}
