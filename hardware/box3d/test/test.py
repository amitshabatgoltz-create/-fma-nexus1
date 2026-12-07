import manifold3d as m, numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as CS
m.set_circular_segments(72)
def cyl(d,h,x,y,z=0,d2=None): return M.cylinder(h,d/2,(d2 if d2 else d)/2).translate([x,y,z])
def box(x0,y0,z0,x1,y1,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def rslot(w,h,r): return CS.square([w-2*r,h-2*r]).translate([-w/2+r,-h/2+r]).offset(r,m.JoinType.Round)
def save(man,name):
    me=man.to_mesh(); t=trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts); t.export(name)
    print(name,'watertight',t.is_watertight,f'{t.volume/1000*1.24:.1f} g',np.round(t.extents,1)); return t
# ---- piece A: screw posts, pilot hole sizes left->right ----
holes=[2.5,2.8,3.1,3.4,3.7]
pitch=13; n=len(holes); Lb=pitch*n+4
A=box(0,0,0,Lb,16,2)
for i,d in enumerate(holes):
    x=4+pitch/2+i*pitch-2
    A=A+cyl(10,20,x,8,0)
    A=A-cyl(d,21,x,8,1.5)
# marker: small tab on the left end = smallest hole side
A=A+box(-6,5,0,0,11,2)
tA=save(A,'test_screw_posts.stl')
# ---- piece B: 2 mm wall panel with all the openings ----
W,Hh,T=104,34,2
B=box(0,0,0,W,Hh,T)
# button hole
B=B-cyl(12.4,T+2,11,17,-1)
# cable hole
B=B-cyl(5.0,T+2,25,17,-1)
# switch
B=B-box(44-9.6,17-6.6,-1,44+9.6,17+6.6,T+1)
# Type-C: rounded slot 11x4.5 + thinned area 18x10 down to 1 mm (from the back side)
B=B-rslot(11,4.5,2.0).extrude(T+2).translate([93,17,-1])
B=B-box(85,11,-0.01,W+1,23,1.0)   # thin area open to the panel edge, so the USB-A can pass   # pocket on the side facing the bed = inside
# countersunk screw holes: clearance 3.5 and 4.5, head up to 7 mm
for x,d in ((64,3.5),(74,4.5)):
    B=B-cyl(d,T+2,x,17,-1)
    B=B-cyl(d,0.01,x,17,T-0.01) - M.cylinder(T*0.9,d/2,7.2/2).translate([x,17,T*0.1+0.001])
tB=save(B,'test_wall_panel.stl')
np.save('tA_v.npy',A.to_mesh().vert_properties[:,:3]);np.save('tA_f.npy',A.to_mesh().tri_verts)
np.save('tB_v.npy',B.to_mesh().vert_properties[:,:3]);np.save('tB_f.npy',B.to_mesh().tri_verts)
