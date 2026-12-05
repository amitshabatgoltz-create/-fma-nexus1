import manifold3d as m, numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as CS
m.set_circular_segments(64)
# ---- parameters (mm) ----
L,W,H=140,82,38      # outside size, same as the old box
HB=19                # height of the bottom half (seam height)
T=2.0                # wall / floor / top thickness
R=5                  # rounded corners
POST_IN=6            # screw post centre distance from outside edge
BTN_D=12.4; BTN_X=28; BTN_Y=(21,41,61)
SW_W,SW_H=19.2,13.2; SW_X=L-26   # switch on lid wall y=0, near Type-C end
CABLE_D=5.6; CABLE_X=L/2          # cable on wall y=W, at the seam
USB_W,USB_H=9.6,3.8; USB_Y=16; USB_Z=6.5   # Type-C slot on end wall x=L
STK_W,STK_H,STK_D=60,25,0.6; STK_X=95      # sticker recess on top

def rrect(l,w,r): return CS.square([l-2*r,w-2*r]).translate([r,r]).offset(r,m.JoinType.Round)
def ext(cs,h,z=0): return cs.extrude(h).translate([0,0,z])
def cyl(d,h,x,y,z=0): return M.cylinder(h,d/2,d/2).translate([x,y,z])
def box(x0,y0,z0,x1,y1,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])

outer=rrect(L,W,R); inner=rrect(L-2*T,W-2*T,R-T).translate([T,T])
posts=[(POST_IN,POST_IN),(L-POST_IN,POST_IN),(POST_IN,W-POST_IN),(L-POST_IN,W-POST_IN)]

# ---- bottom half ----
base=ext(outer,HB)-ext(inner,HB,T)
# alignment lip (not near corners, so it misses the lid posts)
lipo=rrect(L-2*T-0.4,W-2*T-0.4,R-T).translate([T+0.2,T+0.2]); lipi=rrect(L-2*T-2.8,W-2*T-2.8,R-T).translate([T+1.4,T+1.4])
lip=ext(lipo,2,HB)-ext(lipi,2,HB)
for (px,py) in posts: lip=lip-box(px-12,py-12,HB-1,px+12,py+12,HB+3)
base=base+lip
for (px,py) in posts:
    base=base+cyl(7,HB-T,px,py,T)
    base=base-cyl(3.4,HB+1,px,py,-0.5)-cyl(6.2,3,px,py,-0.5)   # screw from below
# Type-C: slot + thin the wall from inside
base=base-box(L-T-1,USB_Y-USB_W/2,USB_Z-USB_H/2,L+1,USB_Y+USB_W/2,USB_Z+USB_H/2)
base=base-box(L-T-1,USB_Y-8,USB_Z-5,L-1.0,USB_Y+8,USB_Z+5)
# cable: lower half of the round hole at the seam
base=base-M.cylinder(T+4,CABLE_D/2,CABLE_D/2).rotate([90,0,0]).translate([CABLE_X,W+1,HB])

# ---- lid (in assembled position) ----
lid=ext(outer,H-HB,HB)-ext(inner,H-HB-T,HB)
for (px,py) in posts:
    lid=lid+cyl(7,H-HB-T,px,py,HB)
    lid=lid-cyl(2.6,13,px,py,HB-0.5)        # pilot hole for the screw
for y in BTN_Y: lid=lid-cyl(BTN_D,T+2,BTN_X,y,H-T-1)
lid=lid-box(STK_X-STK_W/2,W/2-STK_H/2,H-STK_D,STK_X+STK_W/2,W/2+STK_H/2,H+1)
zc=HB+(H-HB-T)/2
lid=lid-box(SW_X-SW_W/2,-1,zc-SW_H/2,SW_X+SW_W/2,T+1,zc+SW_H/2)
lid=lid-M.cylinder(T+4,CABLE_D/2,CABLE_D/2).rotate([90,0,0]).translate([CABLE_X,W+1,HB])

def save(man,name,flip=False):
    mesh=man.to_mesh(); tm=trimesh.Trimesh(mesh.vert_properties[:,:3],mesh.tri_verts)
    if flip:
        tm.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); tm.apply_translation([0,0,-tm.bounds[0][2]])
    tm.export(name); return tm
b=save(base,'fma_box_bottom.stl'); l=save(lid,'fma_box_top.stl',flip=True)
for n,t in (('bottom',b),('top',l)):
    g=t.volume/1000*1.24
    print(f"{n}: watertight={t.is_watertight} volume={t.volume/1000:.1f}cm3  ~{g:.0f}g PLA  bounds={np.round(t.extents,1)}")
np.save('base_v.npy',base.to_mesh().vert_properties[:,:3]); np.save('base_f.npy',base.to_mesh().tri_verts)
np.save('lid_v.npy',lid.to_mesh().vert_properties[:,:3]); np.save('lid_f.npy',lid.to_mesh().tri_verts)
