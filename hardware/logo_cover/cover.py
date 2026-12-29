"""Printed cover for the FMΛ glove logo.
A small black box with no floor: letters cut through the top, 3 slots for diffuser paper,
a notch for the LED connector, a thin flange with sewing holes, curved to the back of the hand.
Sizes are estimates from photos (not measured): print one, then adjust the numbers below."""
import manifold3d as m, numpy as np, trimesh, math
from manifold3d import Manifold as M, CrossSection as CS
m.set_circular_segments(48)

# ---------- sizes (mm) ----------
IW, ID   = 48, 36      # inside: length (across the hand) x width
WALL     = 1.6
LIDT     = 1.2         # top thickness (letters go through it)
LED_H    = 4.5         # room for the LED strip and the L connectors
GAP, RIB = 0.4, 0.6    # paper slot height, rib between slots
NSLOT    = 3
RIB_D    = 1.2         # how far the ribs stick in from the wall
FL, FT   = 4.5, 1.0    # flange width, flange thickness
HOLE, PITCH = 1.6, 5.0 # sewing holes
NX, NW, NH = -18.5, 13.0, 6.5   # connector notch: centre x, width, height (in the near long wall)
HAND_R   = 90          # curve of the back of the hand
# letters
LH, ST, LWD, LG = 14, 3.0, 11, 3.5   # height, stroke, letter width, gap

H = LED_H + NSLOT*(GAP+RIB) + LIDT   # total height
OW, OD = IW+2*WALL, ID+2*WALL

def box(x0,y0,z0,x1,y1,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rrect(l,w,r): return CS.square([l-2*r,w-2*r]).translate([-(l-2*r)/2,-(w-2*r)/2]).offset(r,m.JoinType.Round)
def poly(pts):
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return CS([pts if a>0 else pts[::-1]])

shell = rrect(OW,OD,3).extrude(H) - rrect(IW,ID,1.4).extrude(H-LIDT).translate([0,0,-1])
# flange only along the two long sides, cut flush with the end walls, so the cover can stand on its end to print
fl = box(-OW/2,-OD/2-FL,0,OW/2,OD/2+FL,FT) - rrect(IW,ID,1.4).extrude(FT+2).translate([0,0,-1])
hy = OD/2+FL/2
for x in np.arange(-OW/2+2.5, OW/2-1.5, PITCH):
    for y in (-hy, hy): fl -= M.cylinder(FT+2,HOLE/2).translate([x,y,-1])
body = shell + fl
# 3 sewing holes low in each end wall
for y in (-ID/3,0,ID/3):
    for x0 in (-OW/2-1,IW/2-0.5):
        body -= M.cylinder(WALL+1.5,HOLE/2).rotate([0,90,0]).translate([x0,y,1.8])

# paper slots: ribs on both long walls, open below so paper bends in
z = LED_H
for k in range(NSLOT):
    for side in (-1,1):
        x0 = -IW/2 if side>0 else NX+NW/2+1.5     # near wall: stop before the notch
        y0, y1 = (ID/2-RIB_D, ID/2) if side>0 else (-ID/2, -ID/2+RIB_D)
        body += box(x0,y0,z,IW/2,y1,z+RIB)
    z += RIB+GAP
# connector notch, open at the bottom, through wall and flange
body -= box(NX-NW/2,-OD/2-FL-1,-1,NX+NW/2,-ID/2+0.01,NH)

# letters FMΛ through the top
def bar(x0,y0,x1,y1): return poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def slant(xa,ya,xb,yb,w): return poly([(xa-w/2,ya),(xa+w/2,ya),(xb+w/2,yb),(xb-w/2,yb)])
x = -(3*LWD+2*LG)/2; y = -LH/2
L = [bar(x,y,x+ST,y+LH), bar(x,y+LH-ST,x+LWD,y+LH), bar(x,y+LH/2-ST/2+1,x+LWD-3,y+LH/2+ST/2+1)]
x += LWD+LG
L += [bar(x,y,x+ST,y+LH), bar(x+LWD-ST,y,x+LWD,y+LH),
      slant(x+ST/2,y+LH,x+LWD/2,y+LH*0.38,ST*1.1), slant(x+LWD-ST/2,y+LH,x+LWD/2,y+LH*0.38,ST*1.1)]
x += LWD+LG
L += [slant(x+1.5,y,x+LWD/2,y+LH,ST*1.15), slant(x+LWD-1.5,y,x+LWD/2,y+LH,ST*1.15)]
letters = L[0]
for c in L[1:]: letters = letters + c
body -= letters.extrude(LIDT+2).translate([0,0,H-LIDT-1])

# ---------- curve it to the hand ----------
me = body.to_mesh(); t = trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts)
v, f = trimesh.remesh.subdivide_to_size(t.vertices, t.faces, max_edge=1.5)
xmin = v[:,0].min(); endface = np.isclose(v[:,0], xmin)
xs, zs = v[:,0], v[:,2]
v = np.c_[(HAND_R+zs)*np.sin(xs/HAND_R), v[:,1], (HAND_R+zs)*np.cos(xs/HAND_R)-HAND_R]
c = trimesh.Trimesh(v, f, process=True)
print(f"cover: watertight={c.is_watertight}  {c.volume/1000*1.27:.1f} g PETG  height {H:.1f} mm  size {np.round(c.extents,1)}")
c.export('logo_cover_view.stl')          # as it sits on the hand

# print it standing on its flat end (letters and ribs print as vertical walls, no supports)
n = np.cross(v[endface][1]-v[endface][0], v[endface][2]-v[endface][0]); n/=np.linalg.norm(n)
if np.dot(n, v.mean(0)-v[endface].mean(0)) > 0: n = -n
p = c.copy(); p.apply_transform(trimesh.geometry.align_vectors(n,[0,0,-1]))
p.apply_translation(-p.bounds[0]); p.export('logo_cover.stl')
print("print size", np.round(p.extents,1))
