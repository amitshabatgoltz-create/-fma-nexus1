import manifold3d as m, numpy as np, trimesh
from manifold3d import Manifold as M, CrossSection as CS
m.set_circular_segments(72)
def rslot(w,h): r=h/2*0.95; return CS.square([w-2*r,h-2*r]).translate([-w/2+r,-h/2+r]).offset(r,m.JoinType.Round)
sizes=[(9.4,3.4),(9.8,3.8),(10.2,4.2)]
T=1.5
P=M.cube([60,16,T])
for i,(w,h) in enumerate(sizes):
    x=10+i*20
    P=P-rslot(w,h).extrude(T+2).translate([x,8,-1])
    for k in range(i+1): P=P-M.cylinder(T+2,0.6,0.6).translate([x-3+3*k,2.2,-1])   # 1,2,3 dots = size number
me=P.to_mesh(); t=trimesh.Trimesh(me.vert_properties[:,:3],me.tri_verts); t.export('test_usbc.stl')
print('ok',t.is_watertight,f'{t.volume/1000*1.27:.1f} g')
