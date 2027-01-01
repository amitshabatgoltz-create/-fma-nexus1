"""Compare the click parts of the skull with the parts that were printed and worked (click_test4, lock_test)."""
import trimesh
from manifold3d import Manifold as M, Mesh, CrossSection as CS
import numpy as np
import skull as k, monster3 as m3, lock_test as lk
from click_test4 import arm_cs, frame_cs, box, H, LAND_R
def load(f):
    t=trimesh.load(f); return M(Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
d=lambda a,b: round((a-b).area()+(b-a).area(),3)
# the files themselves, as they will be printed
head=load('skull_head_and_top.stl'); legs=load('skull_legs.stl')
w=box(-7.9,-11.5,11.5,9.9)
for z in (1,2.5,4): 
    plate=head.slice(z).mirror([0,1])            # printed upside down
    print(f"click plate at {z} mm, difference from the tested one:", d(plate^w, frame_cs(m3.T)^w), "mm2; arm missing", round((arm_cs(m3.T)-plate).area(),3))
T=lk.legs(); dz=m3.FL1-lk.FL1
for z in (0.5,2.5,4.5,6,7.5,9,11): print(f"gear and pin {z} mm up, difference:", d(legs.slice(m3.FL1+z), T.slice(lk.FL1+z)), "mm2")
c=CS.circle(lk.CAP_R-0.4,128)
for z in (0.1,1,2.2): print(f"lock at {z} mm, difference:", d(head.translate([-41,0,0]).slice(z)^c, lk.cap().slice(z)^c), "mm2")
