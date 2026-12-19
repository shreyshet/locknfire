"""Render preview images of the base assembly (matplotlib, no GPU)."""
import os, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cadquery as cq
import base
from params import *

HERE = os.path.dirname(os.path.abspath(__file__))
STL = os.path.join(HERE, "..", "stl")
IMG = os.path.join(HERE, "..", "docs", "img"); os.makedirs(IMG, exist_ok=True)

def mesh_of(name, solid=None):
    p = os.path.join(STL, f"{name}.stl")
    if solid is not None or not os.path.exists(p):
        p = f"/tmp/{name}.stl"
        cq.exporters.export(solid, p, tolerance=0.05, angularTolerance=0.2)
    return trimesh.load(p)

COL = {"base_tub": "#8a8f98", "base_lid": "#5d7fb8", "pan_motor_bracket": "#d9822b",
       "pan_pinion": "#2f9e6f", "pan_hub": "#3fae80", "turntable_deck": "#c95b5b",
       "ref_nema17_38mm": "#333333", "ref_lazy_susan": "#b8b8b8", "ref_608": "#555555",
       "ref_m8x90": "#777777", "ref_m8_nut_washer": "#777777", "ref_endstop": "#d4b106"}

def load_all():
    m = {n: mesh_of(n) for n in base.PARTS}
    refs = {"ref_nema17_38mm": lambda: base.nema17_ref(38.0), "ref_lazy_susan": base.lazy_susan_ref,
            "ref_608": base.b608_ref, "ref_m8x90": base.m8_bolt_ref, "ref_m8_nut_washer": base.m8_nut_ref,
            "ref_endstop": base.endstop_ref}
    for n, fn in refs.items():
        m[n] = mesh_of(n, fn())
    return m

def draw3d(ax, meshes, offsets, elev, azim, clip_y=None):
    light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    allpts = []
    for name, mesh in meshes.items():
        mm = mesh.copy()
        if clip_y is not None:
            mm = mm.slice_plane([0, clip_y, 0], [0, 1, 0], cap=True)
        mm.apply_translation(offsets.get(name, (0, 0, 0)))
        tri = mm.vertices[mm.faces]
        shade = 0.45 + 0.55 * np.clip(mm.face_normals @ light, 0, 1)
        base_c = np.array(matplotlib.colors.to_rgb(COL[name]))
        fc = np.clip(base_c[None, :] * shade[:, None], 0, 1)
        pc = Poly3DCollection(tri, facecolors=fc, edgecolors="none", linewidths=0)
        ax.add_collection3d(pc); allpts.append(mm.vertices)
    P = np.vstack(allpts); c = (P.max(0) + P.min(0)) / 2; r = (P.max(0) - P.min(0)).max() / 2
    ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off()

def main():
    m = load_all()
    # 1. exploded view, tub cut in half so the inside shows
    fig = plt.figure(figsize=(9, 12)); ax = fig.add_subplot(111, projection="3d")
    off = {"pan_hub": (0, 0, 40), "ref_608": (0, 0, 40), "ref_m8_nut_washer": (0, 0, 40),
           "base_lid": (0, 0, 75), "ref_lazy_susan": (0, 0, 100), "turntable_deck": (0, 0, 125)}
    mh = dict(m)
    mh["base_tub"] = m["base_tub"].slice_plane([0, 0, 0], [0, 1, 0], cap=True)
    draw3d(ax, mh, off, elev=22, azim=-90)
    ax.set_title("LockNFire v2 base - exploded (tub cut in half)", fontsize=10)
    fig.savefig(os.path.join(IMG, "base_exploded.png"), dpi=110, bbox_inches="tight"); plt.close(fig)

    # 2. 2-D drawings: top layout + section
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(17, 8.5))
    def outline(ax, mesh, z=None, y=None, **kw):
        n = [0, 0, 1] if z is not None else [0, 1, 0]
        o = [0, 0, z] if z is not None else [0, y, 0]
        s = mesh.section(plane_origin=o, plane_normal=n)
        if s is None: return
        for e in s.discrete:
            ax.plot(e[:, 0], e[:, 1] if z is not None else e[:, 2], **kw)
    outline(a1, m["base_tub"], z=10, color="k", lw=0.8)
    outline(a1, m["base_tub"], z=60, color="k", lw=0.6, ls=":")
    outline(a1, m["pan_motor_bracket"], z=30, color=COL["pan_motor_bracket"], lw=1)
    outline(a1, m["ref_nema17_38mm"], z=40, color="#333", lw=0.8, ls="--")
    outline(a1, m["pan_hub"], z=75, color="#2f9e6f", lw=0.6)
    outline(a1, m["pan_pinion"], z=75, color="#2f9e6f", lw=0.8)
    outline(a1, m["ref_endstop"], z=60, color=COL["ref_endstop"], lw=1)
    from matplotlib.patches import Rectangle
    a1.add_patch(Rectangle(UNO_ORIGIN, UNO_W, UNO_H, fill=False, ec="#0b7", lw=1.2))
    a1.text(UNO_ORIGIN[0]+3, UNO_ORIGIN[1]+UNO_H/2+8, "Arduino UNO Q", fontsize=8, color="#0b7")
    a1.add_patch(Rectangle(PERF_ORIGIN, PERF_W, PERF_H, fill=False, ec="#b50", lw=1.2))
    a1.text(PERF_ORIGIN[0]+5, PERF_ORIGIN[1]+12, "7x9 cm perfboard\nESP32 + 2x TMC2209 + buck", fontsize=8, color="#b50")
    a1.add_patch(Rectangle((-LS_SIZE/2, -LS_SIZE/2), LS_SIZE, LS_SIZE, fill=False, ec="#888", ls=":", lw=1))
    a1.text(-LS_SIZE/2+2, LS_SIZE/2-6, "lazy susan (above lid)", fontsize=7, color="#666")
    a1.text(-60, -6, "homing\nswitch", fontsize=7, color="#a80")
    for name, ang, z, size in PANEL:
        x, y = polar(BASE_OD/2 + 9, ang)
        a1.text(x, y, name.replace("_", " "), fontsize=7, ha="center", va="center", color="#a22")
    a1.annotate("", xy=(PAN_CENTRE, -60), xytext=(0, -60), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a1.text(PAN_CENTRE/2, -57, f"{PAN_CENTRE:.3f}", ha="center", fontsize=8)
    a1.text(101, 8, "jack screw", fontsize=7)
    a1.set_aspect("equal"); a1.set_xlim(-120, 125); a1.set_ylim(-120, 120); a1.grid(lw=0.2)
    a1.set_title("Top layout (tub z=10 solid / z=60 dotted, motor+bracket, gears at z=75)", fontsize=10)

    for n in ["base_tub", "base_lid", "pan_motor_bracket", "pan_pinion", "pan_hub", "turntable_deck",
              "ref_nema17_38mm", "ref_lazy_susan", "ref_608", "ref_m8x90", "ref_m8_nut_washer"]:
        outline(a2, m[n], y=0.01, color=COL[n] if n != "base_tub" else "k", lw=1)
    for z, lbl in [(BASE_FLOOR, "floor 3"), (MOTOR_FACE_Z, f"motor face {MOTOR_FACE_Z:.0f}"),
                   (GEAR_Z0, f"gears {GEAR_Z0:.0f}-{GEAR_Z1:.0f}, 608 {B608_Z0:.0f}-{B608_Z0+B608_W:.0f}"),
                   (LID_Z, f"lid {LID_Z:.0f}-{LID_TOP:.0f}"), (LS_Z1, f"lazy susan {LS_Z0:.1f}-{LS_Z1:.1f}"),
                   (DECK_Z1, f"deck top {DECK_Z1:.1f}")]:
        a2.axhline(z, color="#bbb", lw=0.4, ls="--"); a2.text(-118, z+0.8, lbl, fontsize=7)
    a2.set_aspect("equal"); a2.set_xlim(-120, 120); a2.set_ylim(-5, 110); a2.grid(lw=0.2)
    a2.set_title("Section y = 0 (pan axis, M8 pivot, pan motor)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "base_drawing.png"), dpi=120); plt.close(fig)
    print("rendered")

if __name__ == "__main__":
    main()
