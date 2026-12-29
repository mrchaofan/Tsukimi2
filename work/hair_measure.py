import bpy,math,os
from mathutils import Vector
from math import pi,sin,cos
bpy.ops.wm.read_factory_settings(use_empty=True)
module={}
exec(compile(open('work/hair.py').read(),'work/hair.py','exec'),module)
dg=bpy.context.evaluated_depsgraph_get()
for ob in bpy.context.scene.objects:
    if ob.name in ['短发 · 发夹侧','分缝 · 发夹侧']:
        print(ob.name)
        for z in [63,71,76,79,83,90,100]:
            print(z,*[round(ob.ray_cast((115,y,1480-z),(-1,0,0))[1].x-2,1) for y in range(-68,-8,4)])
