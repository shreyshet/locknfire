"""Build every base part to STL/STEP and run clearance checks.  python3 build.py

Exit code 0 only if every check passes.
"""
import os, sys, itertools
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base
from params import PAN_SLOT

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl")
os.makedirs(OUT, exist_ok=True)
TOL = 1e-3   # mm^3


def build():
    solids = {}
    for name, fn in {**base.PARTS, **base.REFS}.items():
        s = fn()
        solids[name] = s
        v = s.val()
        if name in base.PARTS:
            cq.exporters.export(s, os.path.join(OUT, f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
            cq.exporters.export(s, os.path.join(OUT, f"{name}.step"))
        bb = v.BoundingBox()
        print(f"{name:20s} vol {v.Volume()/1000:7.1f} cm3 bbox x[{bb.xmin:7.1f},{bb.xmax:7.1f}] "
              f"y[{bb.ymin:7.1f},{bb.ymax:7.1f}] z[{bb.zmin:6.1f},{bb.zmax:6.1f}] valid={v.isValid()}")
        assert v.isValid(), name
    return solids


def overlap(a, b):
    return a.intersect(b).val().Volume()


def check(label, vol, expect_clear=True):
    ok = (vol < TOL) if expect_clear else (vol > TOL)
    print(f"  {'OK   ' if ok else 'FAIL '} {label:58s} {vol:10.4f} mm3")
    return ok


if __name__ == "__main__":
    s = build()
    print("\nclearance checks (every part, as assembled):")
    physical = ["base_tub", "base_lid", "pan_motor_bracket", "pan_pinion", "pan_hub", "turntable_deck",
                "ref_nema17_48mm", "ref_lazy_susan", "ref_608", "ref_m8x90", "ref_m8_nut_washer", "ref_endstop"]
    results = []
    for a, b in itertools.combinations(physical, 2):
        results.append(check(f"{a} x {b}", overlap(s[a], s[b])))

    print("\nrotation sweep of the homing tab vs stationary parts:")
    for p in ["base_tub", "base_lid", "pan_motor_bracket", "pan_pinion", "ref_nema17_48mm", "ref_endstop",
              "ref_m8x90"]:
        results.append(check(f"tab sweep x {p}", overlap(s["ref_tab_sweep"], s[p])))
    # the tab must actually reach the switch lever region: tab bottom below switch-lever tip, above body
    print("\nmotor bracket at both ends of its slot:")
    for dx in (-PAN_SLOT, PAN_SLOT):
        br = s["pan_motor_bracket"].translate((dx, 0, 0))
        for p in ["base_tub", "base_lid", "ref_tab_sweep"]:
            results.append(check(f"bracket {dx:+.1f} x {p}", overlap(br, s[p])))

    print("\ngear mesh (pinion moved toward the ring gear must start to touch):")
    results.append(check("pinion at nominal centre x hub", overlap(s["pan_pinion"], s["pan_hub"])))
    results.append(check("pinion 0.2 mm closer x hub (should touch)",
                         overlap(s["pan_pinion"].translate((-0.2, 0, 0)), s["pan_hub"]), expect_clear=False))

    n_fail = results.count(False)
    print(f"\nRESULT: {'all clear' if n_fail == 0 else f'{n_fail} FAILED'} ({len(results)} checks)")
    sys.exit(1 if n_fail else 0)
