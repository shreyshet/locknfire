"""Build every part to STL/STEP and run clearance checks.  python3 build.py"""
import os, sys, itertools
import cadquery as cq
sys.path.insert(0, os.path.dirname(__file__))
import base

OUT = os.path.join(os.path.dirname(__file__), "..", "stl")
os.makedirs(OUT, exist_ok=True)

def build():
    solids = {}
    for name, fn in {**base.PARTS, **base.REFS}.items():
        s = fn()
        solids[name] = s
        if name in base.PARTS:
            cq.exporters.export(s, os.path.join(OUT, f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
            cq.exporters.export(s, os.path.join(OUT, f"{name}.step"))
        bb = s.val().BoundingBox()
        print(f"{name:20s} vol {s.val().Volume()/1000:8.1f} cm3  bbox x[{bb.xmin:7.1f},{bb.xmax:7.1f}] "
              f"y[{bb.ymin:7.1f},{bb.ymax:7.1f}] z[{bb.zmin:6.1f},{bb.zmax:6.1f}]  valid={s.val().isValid()}")
    return solids

def interference(solids, pairs):
    bad = 0
    for a, b in pairs:
        v = solids[a].intersect(solids[b]).val().Volume() if True else 0
        flag = "OK" if v < 1e-3 else "CLASH"
        bad += flag == "CLASH"
        print(f"  {a:18s} x {b:18s} overlap {v:9.4f} mm3  {flag}")
    return bad

if __name__ == "__main__":
    s = build()
    stationary = ["base_tub", "base_lid", "pan_motor_bracket", "bearing_retainer"]
    pairs = list(itertools.combinations(stationary, 2))
    pairs += [(p, "ref_ring_gear") for p in stationary + ["pan_pinion"]]
    pairs += [(p, "ref_nema17_48mm") for p in ["base_tub", "base_lid", "pan_motor_bracket"]]
    pairs += [(p, "pan_pinion") for p in stationary]
    print("\nclearance checks:")
    n = interference(s, pairs)
    print("\nRESULT:", "all clear" if n == 0 else f"{n} clashes")
