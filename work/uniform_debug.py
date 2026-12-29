import bpy
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('work/uniform.py').read(),globals())
c=next(o for o in bpy.context.scene.objects if o.name.startswith('水手领'))
for k in range(3):
    d=bpy.context.evaluated_depsgraph_get()
    t=BVHTree.FromObject(c,d)
    o=c.evaluated_get(d)
    hit=[(a,b) for a,b in t.overlap(t) if a<b]
    print(k,len(hit),len(o.data.polygons))
    print(Counter((round(p.x/5)*5,round(p.y/5)*5,round(p.z/5)*5) for p in (o.data.polygons[a].center for a,b in hit)).most_common(12))
    if k<2:c.modifiers.remove(c.modifiers[-1])
