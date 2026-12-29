"""Desk-side pencil tray: hangs on the side of a school desk, held by a screw clamp.
Two compartments: narrow for pencils and pens, wide for scissors and a sharpener.
x = along the desk edge, y = away from the desk (desk is y<0), z = up (desk top at z=0)."""
import manifold3d as m, numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as CS
m.set_circular_segments(64)

# ---------- sizes (mm) ----------
IL      = 210           # inside length (pencils ~19 cm; one end slopes 45 deg for printing)
NARROW, WIDE = 24, 44   # compartment widths
DEPTH   = 28            # inside depth
WALL, FLOOR = 1.2, 1.2
SPINE   = 2.4           # back wall, the side against the desk
TOP     = 3.0           # tray top and top jaw stand this far above the desk top
JAW_D   = 26            # how far the jaws reach in under/over the desk
JAW_T   = 3.0           # top jaw thickness (the only thing on the desk)
CLAMP_W = 60            # clamp width at the jaw tips (wider at the tray, 45 deg ends)
GAP     = 42            # top jaw to lower jaw: desks up to about 40 mm thick
LJAW_T  = 5.0
SCREW_Y = -14
SCREW_R, ECC, PITCH = 6.0, 1.0, 3.0   # eccentric-circle thread
FIT     = 0.4           # extra radius in the nut
BOSS_R, BOSS_H = 12, 12
SCREW_L = 55            # thread length

TW = SPINE + NARROW + WALL + WIDE + WALL      # tray width
L  = IL + 2*WALL
zt, zb = TOP, TOP - DEPTH - FLOOR             # tray top / bottom
def box(x0,y0,z0,x1,y1,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def poly(pts):
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))
    return CS([pts if a>0 else pts[::-1]])

# ---- tray ----
tray = box(0,0,zb,L,TW,zt)
y = SPINE
for w in (NARROW, WIDE):
    comp = box(WALL,y,zb+FLOOR,L-WALL,y+w,zt+1)
    # 45 deg slope inside the far end (x=L), so the end prints without a bridge when standing on x=0
    wedge = poly([(L-WALL+1,zb+FLOOR-0.5),(L-WALL+1,zt+2),(L-WALL-(zt+2-zb-FLOOR-0.5),zt+2)])   # meets the end wall 0.5 above the floor   # in x-z
    wedge = wedge.extrude(w+2).rotate([90,0,0]).translate([0,y+w+1,0])
    tray -= (comp - wedge)
    # hollow inside the slope: 1.6 mm plate on the slope, 1.2 mm cap at the top
    t, cap, d = 1.6*2**0.5, 1.2, zt-zb-FLOOR
    hollow = poly([(L-WALL,zb+FLOOR+t),(L-WALL,zt-cap),(L-WALL-d+t+cap,zt-cap)])
    tray -= hollow.extrude(w-0.02).rotate([90,0,0]).translate([0,y+w-0.01,0])
    y += w + WALL

# ---- clamp: tapered plates (45 deg ends), centred on the tray ----
xc = L/2
def tapered_plate(y0,y1,z0,z1):     # trapezoid in x-y: CLAMP_W at y0 (tip), grows 45 deg toward y1
    half_tip, half_base = CLAMP_W/2, CLAMP_W/2 + (y1-y0)
    return poly([(xc-half_tip,y0),(xc+half_tip,y0),(xc+half_base,y1),(xc-half_base,y1)]).extrude(z1-z0).translate([0,0,z0])
zl = -GAP - LJAW_T
top_jaw = tapered_plate(-JAW_D, SPINE, 0, JAW_T)
low_jaw = tapered_plate(-JAW_D, SPINE, zl, -GAP)
# spine below the tray, down to the lower jaw (tapered ends in x-z)
h = zb - zl
z0 = zl + LJAW_T/2; hw = CLAMP_W/2 + JAW_D - 3
spine = poly([(xc-hw,z0),(xc+hw,z0),(xc+hw+(zb+0.5-z0),zb+0.5),(xc-hw-(zb+0.5-z0),zb+0.5)])
spine = spine.extrude(SPINE+0.6).rotate([90,0,0]).translate([0,SPINE+0.6,0])
boss = M.cylinder(BOSS_H,BOSS_R).translate([xc,SCREW_Y,zl-BOSS_H])
# 45 deg cone under the boss joins it to the jaw without an overhang in either print direction
body = tray + top_jaw + low_jaw + spine + boss

def thread(r, length):
    turns = length/PITCH
    cs = CS.circle(r).translate([ECC,0])
    return cs.extrude(length, n_divisions=int(length/0.25), twist_degrees=-360*turns)
nut = thread(SCREW_R+FIT, BOSS_H+LJAW_T+2).translate([xc,SCREW_Y,zl-BOSS_H-1])
body -= nut

# ---- screw with knob (printed separately, knob down) ----
KNOB_R, KNOB_H = 16, 9
knob = M.cylinder(KNOB_H,KNOB_R)
for k in range(12):
    a = 2*np.pi*k/12
    knob -= M.cylinder(KNOB_H+2,2.2).translate([KNOB_R*np.cos(a),KNOB_R*np.sin(a),-1])
screw = knob + thread(SCREW_R, SCREW_L).translate([0,0,KNOB_H]) \
        + M.cylinder(1.2, SCREW_R+ECC, SCREW_R+ECC-1.2).translate([0,0,KNOB_H+SCREW_L])

def tm(x):
    me=x.to_mesh(); t=trimesh.Trimesh(me.vert_properties[:,:3], me.tri_verts); t.merge_vertices(); return t
tb, ts = tm(body), tm(screw)
tb.export('desk_tray_view.stl')
# print the tray standing on its x=0 end: every wall is vertical, the far end slopes 45 deg
p = tb.copy(); p.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[0,1,0])); p.apply_translation(-p.bounds[0])
p.export('desk_tray.stl'); ts.export('desk_tray_screw.stl')
for n,t in (('tray',p),('screw',ts)):
    print(f"{n}: watertight={t.is_watertight} {t.volume/1000*1.27:.0f} g PETG  print size {np.round(t.extents,1)}")
