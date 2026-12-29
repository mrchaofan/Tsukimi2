import bpy,sys
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('work/uniform.py').read(),{})
clothes=[m for m in bpy.context.scene.objects if m.type=='MESH']
exec(open('work/limbs.py').read(),{})
d=bpy.context.evaluated_depsgraph_get()
L=[m for m in bpy.context.scene.objects if m.type=='MESH' and m not in clothes and any(w.co.z > 595 for w in m.data.vertices)]
trees={m:BVHTree.FromObject(m,d) for m in clothes+L}
for i,c in enumerate(clothes):
    for m in (clothes+L)[i:]:
        hit=trees[c].overlap(trees[m])
        if c==m:hit=[(a,b) for a,b in hit if a<b]
        if hit:
            ev=c.evaluated_get(d)
            pts=[ev.data.polygons[a].center for a,b in hit]
            print(c.name,m.name,len(hit),tuple([round(min(p[j] for p in pts),1) for j in range(3)]),tuple([round(max(p[j] for p in pts),1) for j in range(3)]))
