"""Involute herringbone spur gears for CadQuery (no external gear library)."""
import math
import cadquery as cq


def _involute(rb, t):
    return (rb * (math.cos(t) + t * math.sin(t)), rb * (math.sin(t) - t * math.cos(t)))


def gear_profile(module, teeth, pressure_angle=20.0, backlash=0.0, clearance=0.25, n=12):
    """Closed 2-D outline (list of xy) of an external involute spur gear.

    backlash: total tooth thinning at the pitch circle (mm), split over both flanks.
    clearance: dedendum = (1 + clearance) * module.
    """
    pa = math.radians(pressure_angle)
    rp = module * teeth / 2
    rb = rp * math.cos(pa)
    ra = rp + module
    rf = max(rp - (1 + clearance) * module, 0.5)

    # half tooth angle at pitch circle, thinned for backlash
    half_thick = (math.pi * module / 2 - backlash / 2) / 2      # half arc thickness at rp
    inv = lambda a: math.tan(a) - a
    half_ang = half_thick / rp + inv(pa)                        # angle from tooth centre to base-circle start

    t_max = math.sqrt((ra / rb) ** 2 - 1)
    r_start = max(rb, rf)
    t_min = math.sqrt(max((r_start / rb) ** 2 - 1, 0.0))
    flank = []
    for i in range(n + 1):
        t = t_min + (t_max - t_min) * i / n
        x, y = _involute(rb, t)
        r = math.hypot(x, y)
        a = math.atan2(y, x)
        flank.append((r, half_ang - a))     # polar: radius, angle offset from tooth centre (+ side)

    pts = []
    pitch_ang = 2 * math.pi / teeth
    for k in range(teeth):
        c = k * pitch_ang
        # root point(s) before this tooth (radial line down to root circle if rb > rf)
        a_root = c - flank[0][1]
        pts.append((rf * math.cos(a_root), rf * math.sin(a_root)))
        for r, off in flank:                                   # left flank, rising
            pts.append((r * math.cos(c - off), r * math.sin(c - off)))
        for r, off in reversed(flank):                         # right flank, falling
            pts.append((r * math.cos(c + off), r * math.sin(c + off)))
        a_root2 = c + flank[0][1]
        pts.append((rf * math.cos(a_root2), rf * math.sin(a_root2)))
    # drop consecutive duplicates (happens when the base circle is inside the root circle)
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-4:
            out.append(p)
    if math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-4:
        out.pop()
    return out


def herringbone(module, teeth, face, helix_deg, backlash=0.0, pressure_angle=20.0, handed=1):
    """Herringbone gear solid, face centred on z = face/2, bottom at z = 0.

    handed=+1 for one gear, -1 for its mate (the mating gear must twist the other way).
    """
    rp = module * teeth / 2
    half = face / 2
    twist = math.degrees(half * math.tan(math.radians(helix_deg)) / rp) * handed
    prof = gear_profile(module, teeth, pressure_angle, backlash)
    lower = cq.Workplane("XY").polyline(prof).close().twistExtrude(half, twist)
    upper = (cq.Workplane("XY").workplane(offset=half).transformed(rotate=(0, 0, twist))
             .polyline(prof).close().twistExtrude(half, -twist))
    return lower.union(upper, clean=True)


def pitch_radius(module, teeth):
    return module * teeth / 2


def outside_radius(module, teeth):
    return module * teeth / 2 + module
