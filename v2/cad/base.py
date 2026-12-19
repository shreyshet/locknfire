"""LockNFire v2 - BASE assembly (pan axis).

Stationary parts:
  base_tub          - 200 mm shell: floor, wall, M8 pivot column, electronics standoffs,
                      panel cut-outs, lid-screw bosses, pan-motor slots + jack-screw boss,
                      pan homing-switch post
  base_lid          - 6 mm lid with a square pocket for the 4 in lazy-susan bearing
  pan_motor_bracket - holds the pan NEMA 17 face-up; slides radially to set gear mesh
  pan_pinion        - 15T m1.25 herringbone, 5 mm D-bore + M3 set screw
Rotating parts:
  pan_hub           - 90T ring gear + 608ZZ pivot boss + tube through the lazy susan + homing tab
  turntable_deck    - sits on the lazy susan, screws to the hub; the yoke mounts here (next step)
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

    # centre pivot: thickened floor with a hex pocket (from below) for the M8 bolt head,
    # column up to the 608 in the ring-gear web
    tub = tub.union(_cyl(30.0, FLOOR_BOSS_T))
    tub = tub.union(_cyl(COLUMN_D, COLUMN_BODY_TOP - FLOOR_BOSS_T, z=FLOOR_BOSS_T))
    tub = tub.union(_cyl(B608_INNER_LAND_D, COLUMN_STEP_TOP - COLUMN_BODY_TOP, z=COLUMN_BODY_TOP))
    tub = tub.cut(_cyl(M8_CLEAR, COLUMN_STEP_TOP + 1))
    tub = tub.cut(cq.Workplane("XY").polygon(6, M8_HEAD_AF / math.cos(math.pi / 6) + 0.4)
                  .extrude(M8_HEAD_H))
    # pan homing switch post: switch (20 x 6.4 x 10) screws to the post's inner face with M2,
    # lever up, so the tab under the hub spoke presses it once per revolution
    ex, ey = polar(ENDSTOP_R, ENDSTOP_ANGLE)            # switch centre
    sw_t = 6.4
    post_t = 6.0
    post_top = HOME_TAB_Z0 - 2.3                       # 58.5: switch body top flush with post
    # post sits radially outside the switch (more negative x at 180 deg)
    px = ex - sw_t / 2 - post_t / 2
    post = (cq.Workplane("XY").workplane(offset=BASE_FLOOR).center(px, ey)
            .rect(post_t, 18.0).extrude(post_top - BASE_FLOOR))
    tub = tub.union(post)
    for sy in (-4.75, 4.75):                           # vertical M2 slots, 6 mm of adjustment
        slot = (cq.Workplane("YZ").workplane(offset=px - post_t / 2 - 1).center(ey + sy, post_top - 8.0)
                .slot2D(6.0 + 2.2, 2.2, 90).extrude(post_t + 2))
        tub = tub.cut(slot)
    return tub


# ------------------------------------------------------------------ lid
def base_lid():
    z0 = LID_Z
    lid = _cyl(BASE_OD, LID_T, z=z0)
    # square pocket for the lazy-susan's lower plate
    lid = lid.cut(cq.Workplane("XY").workplane(offset=LID_TOP - LS_POCKET_D)
                  .rect(LS_POCKET, LS_POCKET).extrude(LS_POCKET_D + 1))
    # hub tube passes through
    lid = lid.cut(_cyl(HUB_TUBE_OD + 4.0, LID_T + 1, z=z0 - 0.5))
    # lid screws with counterbores
    for a in LID_SCREW_ANGLES:
        x, y = polar(LID_SCREW_R, a)
        lid = lid.cut(_cyl(M3_CLEAR, LID_T, x, y, z0))
        lid = lid.cut(_cyl(M3_HEAD_D + 0.4, 2.0, x, y, LID_TOP - 2.0))
    # stiffening ribs underneath, clear of the ring gear (r <= 57.5) and away from the motor at 0 deg
    for a in LID_RIB_ANGLES:
        rib = (cq.Workplane("XY").workplane(offset=z0 - LID_RIB_H)
               .transformed(rotate=(0, 0, a)).center((LID_RIB_R0 + LID_RIB_R1) / 2, 0)
               .rect(LID_RIB_R1 - LID_RIB_R0, LID_RIB_W).extrude(LID_RIB_H))
        lid = lid.union(rib)
    return lid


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


# ------------------------------------------------------------------ rotating hub
def pan_hub():
    g = herringbone(GEAR_MODULE, RING_TEETH, GEAR_FACE, GEAR_HELIX, GEAR_BACKLASH / 2, handed=1)
    g = g.translate((0, 0, GEAR_Z0))
    # cable windows through the web between the spokes
    win = _cyl(2 * HUB_WINDOW_R1, GEAR_FACE, z=GEAR_Z0).cut(_cyl(2 * HUB_WINDOW_R0, GEAR_FACE, z=GEAR_Z0))
    for a in HUB_SPOKES:
        spoke = (cq.Workplane("XY").workplane(offset=GEAR_Z0).transformed(rotate=(0, 0, a))
                 .center(HUB_WINDOW_R1 / 2 + 5, 0).rect(HUB_WINDOW_R1 + 10, HUB_SPOKE_W).extrude(GEAR_FACE))
        win = win.cut(spoke)
    g = g.cut(win)
    # 608 pocket (open at the top of the web) above a 2 mm ledge that holds the outer ring
    g = g.cut(_cyl(B608_POCKET_D, GEAR_Z1 - B608_Z0 + 0.01, z=B608_Z0))
    g = g.cut(_cyl(B608_OUTER_LEDGE_ID, B608_LEDGE_T, z=GEAR_Z0))
    # tube up through the lid and the lazy susan to the deck
    tube = _cyl(HUB_TUBE_OD, LS_Z1 - GEAR_Z1, z=GEAR_Z1).cut(_cyl(HUB_TUBE_ID, LS_Z1 - GEAR_Z1, z=GEAR_Z1))
    g = g.union(tube)
    # three inward lugs at the tube top with inserts for the deck screws
    lug_h = 8.0
    for a in HUB_SPOKES:
        x, y = polar(HUB_LUG_R, a)
        lug = _cyl(8.0, lug_h, x, y, LS_Z1 - lug_h)
        lug = lug.union(cq.Workplane("XY").workplane(offset=LS_Z1 - lug_h).transformed(rotate=(0, 0, a))
                        .center((HUB_LUG_R + HUB_TUBE_ID / 2 + 1) / 2, 0)
                        .rect(HUB_TUBE_ID / 2 + 1 - HUB_LUG_R, 8.0).extrude(lug_h))
        g = g.union(lug)
        g = g.cut(_cyl(INSERT_M3_D, INSERT_M3_DEPTH, x, y, LS_Z1 - INSERT_M3_DEPTH))
    # homing tab under one spoke
    tab = (cq.Workplane("XY").workplane(offset=HOME_TAB_Z0).transformed(rotate=(0, 0, HOME_TAB_ANGLE))
           .center((HOME_TAB_R0 + HOME_TAB_R1) / 2, 0)
           .rect(HOME_TAB_R1 - HOME_TAB_R0, 6.0).extrude(GEAR_Z0 - HOME_TAB_Z0 + 0.5))
    g = g.union(tab)
    return g


def turntable_deck():
    d = _cyl(DECK_OD, DECK_T, z=DECK_Z0)
    d = d.cut(cq.Workplane("XY").workplane(offset=DECK_Z0 - 0.01)
              .rect(LS_POCKET, LS_POCKET).extrude(LS_POCKET_D + 0.01))
    d = d.cut(_cyl(HUB_TUBE_ID, DECK_T + 1, z=DECK_Z0 - 0.5))          # cables + nut access
    for a in HUB_SPOKES:
        x, y = polar(HUB_LUG_R, a)
        d = d.cut(_cyl(M3_CLEAR, DECK_T + 1, x, y, DECK_Z0 - 0.5))
        d = d.cut(_cyl(M3_HEAD_D + 0.4, 3.2, x, y, DECK_Z1 - 3.2))
    for a in DECK_INSERT_ANGLES:
        x, y = polar(DECK_INSERT_R, a + 22.5)
        d = d.cut(_cyl(INSERT_M3_D, 5.0, x, y, DECK_Z1 - 5.0))
    return d


# ------------------------------------------------------------------ reference (purchased) parts
def lazy_susan_ref():
    return (cq.Workplane("XY").workplane(offset=LS_Z0).rect(LS_SIZE, LS_SIZE).extrude(LS_H)
            .cut(_cyl(LS_ID, LS_H, z=LS_Z0)))


def b608_ref():
    return _cyl(B608_OD, B608_W, z=B608_Z0).cut(_cyl(B608_ID, B608_W, z=B608_Z0))


def m8_bolt_ref(length=90.0):
    head = cq.Workplane("XY").polygon(6, M8_HEAD_AF / math.cos(math.pi / 6)).extrude(M8_HEAD_H)
    return head.union(_cyl(8.0, length, z=M8_HEAD_H))


def m8_nut_ref():
    washer = _cyl(16.0, 1.6, z=B608_Z0 + B608_W).cut(_cyl(8.4, 1.6, z=B608_Z0 + B608_W))
    nut = (cq.Workplane("XY").workplane(offset=B608_Z0 + B608_W + 1.6)
           .polygon(6, M8_HEAD_AF / math.cos(math.pi / 6)).extrude(8.0)
           .cut(_cyl(8.0, 8.0, z=B608_Z0 + B608_W + 1.6)))
    return washer.union(nut)


def endstop_ref():
    ex, ey = polar(ENDSTOP_R, ENDSTOP_ANGLE)
    return (cq.Workplane("XY").workplane(offset=HOME_TAB_Z0 - 2.3 - 10.0).center(ex, ey)
            .rect(6.4, 20.0).extrude(10.0))


def tab_sweep_ref():
    """Volume swept by the homing tab over a full turn - nothing stationary may enter it."""
    return (_cyl(2 * HOME_TAB_R1, GEAR_Z0 - HOME_TAB_Z0, z=HOME_TAB_Z0)
            .cut(_cyl(2 * HOME_TAB_R0, GEAR_Z0 - HOME_TAB_Z0, z=HOME_TAB_Z0)))


def nema17_ref(length=40.0):
    body = (cq.Workplane("XY").workplane(offset=MOTOR_FACE_Z - length).center(PAN_CENTRE, 0)
            .rect(NEMA_W, NEMA_W).extrude(length).edges("|Z").chamfer(4.0))
    boss = _cyl(NEMA_BOSS_D, NEMA_BOSS_H, PAN_CENTRE, 0, MOTOR_FACE_Z)
    shaft = _cyl(NEMA_SHAFT_D, NEMA_SHAFT_LEN, PAN_CENTRE, 0, MOTOR_FACE_Z)
    flat_x = PAN_CENTRE + NEMA_SHAFT_FLAT - NEMA_SHAFT_D / 2          # D-flat on the +X side
    shaft = shaft.cut(cq.Workplane("XY").workplane(offset=MOTOR_FACE_Z + 3.5).center(flat_x + 2, 0)
                      .rect(4, 8).extrude(NEMA_SHAFT_LEN - 3.5))       # 20 mm D-cut from the tip
    return body.union(boss).union(shaft)


PARTS = {
    "base_tub": base_tub,
    "base_lid": base_lid,
    "pan_motor_bracket": pan_motor_bracket,
    "pan_pinion": pan_pinion,
    "pan_hub": pan_hub,
    "turntable_deck": turntable_deck,
}
REFS = {
    "ref_nema17_48mm": lambda: nema17_ref(48.0),
    "ref_lazy_susan": lazy_susan_ref,
    "ref_608": b608_ref,
    "ref_m8x90": m8_bolt_ref,
    "ref_m8_nut_washer": m8_nut_ref,
    "ref_endstop": endstop_ref,
    "ref_tab_sweep": tab_sweep_ref,
}
