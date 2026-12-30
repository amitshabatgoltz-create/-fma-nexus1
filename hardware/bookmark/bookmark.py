"""Corner bookmark: flat plate with a diagonal slit; the page corner goes through the slit.
Usage: python bookmark.py  -> bookmark_test.stl: 3 slit widths, marked with 1 / 2 / 3 holes"""
import numpy as np, trimesh
from manifold3d import CrossSection as CS, JoinType

SIZE   = 36     # along each page edge
CUT    = 46     # the back strip ends at x+y = CUT
T      = 0.6    # 3 layers of 0.2
MARGIN = 3.4    # plastic left at each slit end
SLIT_C = 34.4   # slit centre line: x+y = SLIT_C
SLITS  = (0.5, 0.8, 1.1)

def bookmark(slit, holes=0):
    d = CUT - SIZE
    p = CS([[(0,0),(SIZE,0),(SIZE,d),(d,SIZE),(0,SIZE)]])
    p = p.offset(-1.5, JoinType.Round, 2, 48).offset(1.5, JoinType.Round, 2, 48)
    length = (SLIT_C - 2*MARGIN) * 2**0.5
    p -= CS.square([length, slit], True).rotate(-45).translate([SLIT_C/2, SLIT_C/2])
    for k in range(holes):
        p -= CS.circle(1, 32).translate([6 + 4*k, 6])
    return p.extrude(T)

if __name__ == "__main__":
    out = []
    for i, s in enumerate(SLITS):
        me = bookmark(s, i+1).to_mesh()
        t = trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts)
        t.apply_translation([i*(SIZE+6), 0, 0]); out.append(t)
        print(s, "mm slit:", "watertight", t.is_watertight, "bodies", t.body_count, f"{t.volume/1000*1.27:.2f} g")
    a = trimesh.util.concatenate(out); a.export("bookmark_test.stl"); print(a.extents)
