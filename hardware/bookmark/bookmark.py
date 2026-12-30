"""Corner bookmark: flat plate with a diagonal slit; the page corner goes through the slit.
Usage: python bookmark.py
  bookmark_test.stl            3 slit widths, 0.6 thick, marked with 1 / 2 / 3 holes
  bookmark_thickness_test.stl  chosen slit, strip 0.6, body 1.0 thick (1 hole) and 1.4 thick (2 holes)"""
import trimesh
from manifold3d import CrossSection as CS, JoinType

SIZE   = 36     # along each page edge
CUT    = 46     # the back strip ends at x+y = CUT
STRIP_T = 0.6   # back strip: 3 layers, thin so it follows the page
MARGIN = 3.4    # plastic left at each slit end
SLIT_C = 34.4   # slit centre line: x+y = SLIT_C
SLITS  = (0.5, 0.8, 1.1)
SLIT   = 0.8    # chosen after the first test: holds well

def bookmark(slit, holes=0, t=0.6):   # t = body thickness; the back strip stays STRIP_T
    d = CUT - SIZE
    p = CS([[(0,0),(SIZE,0),(SIZE,d),(d,SIZE),(0,SIZE)]])
    p = p.offset(-1.5, JoinType.Round, 2, 48).offset(1.5, JoinType.Round, 2, 48)
    length = (SLIT_C - 2*MARGIN) * 2**0.5
    p -= CS.square([length, slit], True).rotate(-45).translate([SLIT_C/2, SLIT_C/2])
    for k in range(holes):
        p -= CS.circle(1, 32).translate([6 + 4*k, 6])
    body = p ^ CS([[(-1,-1),(SLIT_C+1,-1),(-1,SLIT_C+1)]])   # everything on the corner side of the slit
    return p.extrude(STRIP_T) + body.extrude(t)

def save(specs, fname):   # specs: (slit, holes, thickness)
    out = []
    for i, (slit, holes, t) in enumerate(specs):
        me = bookmark(slit, holes, t).to_mesh()
        b = trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts)
        b.apply_translation([i*(SIZE+6), 0, 0]); out.append(b)
        print(f"{fname}: slit {slit}, thickness {t}, watertight {b.is_watertight}, bodies {b.body_count}, {b.volume/1000*1.27:.2f} g")
    trimesh.util.concatenate(out).export(fname)

if __name__ == "__main__":
    save([(s, i+1, 0.6) for i, s in enumerate(SLITS)], "bookmark_test.stl")
    save([(SLIT, 1, 1.0), (SLIT, 2, 1.4)], "bookmark_thickness_test.stl")
