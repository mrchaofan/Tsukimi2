import bpy, math,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
module={}
exec(compile(open('work/hair.py').read(),'work/hair.py','exec'),module)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
for ob in bpy.context.scene.objects:
    me=ob.evaluated_get(dg).data
    print(ob.name,len(me.vertices),len(me.polygons),len(me.loop_triangles))
    if ob.name.startswith(("分缝","短发")):
        mm=ob.data
        directions=np.array([f.normal.dot((f.center-Vector((2,-7,1369))).normalized()) for f in mm.polygons])
        print(np.percentile(directions,[0,1,5,25,50,75,95]),'inward',sum(directions<0))
    print('bad?',ob.data.validate(), 'tiny',sum(f.area<1.e-8 for f in ob.data.polygons))
