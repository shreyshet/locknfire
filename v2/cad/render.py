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

COL = {"base_tub": "#8a8f98", "base_lid": "#5d7fb8", "bearing_retainer": "#3b4f73",
       "pan_motor_bracket": "#d9822b", "pan_pinion": "#2f9e6f", "ref_ring_gear": "#9fd4bb",
       "ref_nema17_48mm": "#333333", "bearing": "#c9c9c9"}

def bearing():
    z = BRG_SEAT_Z
    return (cq.Workplane("XY").workplane(offset=z).circle(BRG_OD/2).circle(BRG_ID/2).extrude(BRG_W))

def load_all():
    m = {n: mesh_of(n) for n in base.PARTS}
    m["ref_ring_gear"] = mesh_of("ref_ring_gear", base.ref_ring_gear())
    m["ref_nema17_48mm"] = mesh_of("ref_nema17_48mm", base.nema17_ref(48.0))
    m["bearing"] = mesh_of("bearing", bearing())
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
    # 1. exploded view
    fig = plt.figure(figsize=(9, 11)); ax = fig.add_subplot(111, projection="3d")
    off = {"pan_motor_bracket": (0, 0, 0), "ref_nema17_48mm": (0, 0, 0), "pan_pinion": (0, 0, 25),
           "ref_ring_gear": (0, 0, 45), "base_lid": (0, 0, 80), "bearing": (0, 0, 105),
           "bearing_retainer": (0, 0, 130)}
    m_half = dict(m); m_half["base_tub"] = m["base_tub"].slice_plane([0, 0, 0], [0, 1, 0], cap=True)
    draw3d(ax, m_half, off, elev=24, azim=-90)
    ax.set_title("LockNFire v2 base - exploded (ring gear = hub part, shown for reference)", fontsize=10)
    fig.savefig(os.path.join(IMG, "base_exploded.png"), dpi=110, bbox_inches="tight"); plt.close(fig)

    # 3. 2-D drawings: top layout + section with dimensions
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 8))
    def outline(ax, mesh, z=None, y=None, **kw):
        n = [0, 0, 1] if z is not None else [0, 1, 0]
        o = [0, 0, z] if z is not None else [0, y, 0]
        s = mesh.section(plane_origin=o, plane_normal=n)
        if s is None: return
        for e in s.discrete:
            ax.plot(e[:, 0], e[:, 1] if z is not None else e[:, 2], **kw)
    outline(a1, m["base_tub"], z=10, color="k", lw=0.8)
    outline(a1, m["pan_motor_bracket"], z=30, color=COL["pan_motor_bracket"], lw=1)
    outline(a1, m["ref_nema17_48mm"], z=30, color="#333", lw=0.8, ls="--")
    outline(a1, m["ref_ring_gear"], z=69, color="#2f9e6f", lw=0.6)
    outline(a1, m["pan_pinion"], z=69, color="#2f9e6f", lw=0.8)
    from matplotlib.patches import Rectangle, Circle
    a1.add_patch(Rectangle(UNO_ORIGIN, UNO_W, UNO_H, fill=False, ec="#0b7", lw=1.2))
    a1.text(UNO_ORIGIN[0]+3, UNO_ORIGIN[1]+UNO_H/2, "Arduino UNO Q\n68.6 x 53.3", fontsize=8, color="#0b7")
    a1.add_patch(Rectangle(PERF_ORIGIN, PERF_W, PERF_H, fill=False, ec="#b50", lw=1.2))
    a1.text(PERF_ORIGIN[0]+5, PERF_ORIGIN[1]+PERF_H/2, "7x9 cm perfboard\nESP32 + 2x TMC2209 + buck", fontsize=8, color="#b50")
    a1.add_patch(Circle((0, 0), BRG_OD/2, fill=False, ec="#5d7fb8", ls=":", lw=1))
    a1.text(-20, -3, "61814 above", fontsize=7, color="#5d7fb8")
    for name, ang, z, size in PANEL:
        x, y = polar(BASE_OD/2 + 9, ang)
        a1.text(x, y, name.replace("_", " "), fontsize=7, ha="center", va="center", color="#a22")
    a1.annotate("", xy=(PAN_CENTRE, -60), xytext=(0, -60), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a1.text(PAN_CENTRE/2, -57, f"{PAN_CENTRE:.3f}", ha="center", fontsize=8)
    a1.text(100, 8, "jack screw\n(M3, from outside)", fontsize=7)
    a1.set_aspect("equal"); a1.set_xlim(-120, 125); a1.set_ylim(-120, 120); a1.grid(lw=0.2)
    a1.set_title("Top layout (z = 10 tub, z = 30 bracket/motor, z = 69 gears)", fontsize=10)

    for n in ["base_tub", "base_lid", "bearing_retainer", "pan_motor_bracket", "pan_pinion",
              "ref_ring_gear", "ref_nema17_48mm", "bearing"]:
        outline(a2, m[n], y=0.01, color=COL[n] if n != "base_tub" else "k", lw=1)
    for z, lbl in [(BASE_FLOOR, "floor 3"), (MOTOR_FACE_Z, f"motor face {MOTOR_FACE_Z:.0f}"),
                   (GEAR_Z0, f"gear {GEAR_Z0:.0f}-{GEAR_Z1:.0f}"), (LID_Z, f"lid {LID_Z:.0f}"),
                   (BRG_SEAT_Z, f"bearing seat {BRG_SEAT_Z:.0f}"), (BRG_SEAT_Z+BRG_W+BRG_RETAINER_T, "retainer top 97")]:
        a2.axhline(z, color="#bbb", lw=0.4, ls="--"); a2.text(-118, z+0.8, lbl, fontsize=7)
    a2.set_aspect("equal"); a2.set_xlim(-120, 120); a2.set_ylim(-5, 110); a2.grid(lw=0.2)
    a2.set_title("Section y = 0 (through pan axis and pan motor)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(IMG, "base_drawing.png"), dpi=120); plt.close(fig)
    print("rendered")

if __name__ == "__main__":
    main()
