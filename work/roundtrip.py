import bpy,numpy as np,json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=bpy.path.abspath('//Tsukimi.glb'))
bpy.context.view_layer.update()
G=json.load(open('work/bounds.json'))
res={};lo=[];hi=[];n=0
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 name=o.name.split(' / export')[0]
 d=np.array([tuple(o.matrix_world@Vector(v)) for v in o.bound_box])
 n+=len(o.data.loop_triangles)
 lo.append(d.min(0));hi.append(d.max(0))
 res[name]=float(np.max(abs(np.array(G[name])-np.array([d.min(0),d.max(0)])))) if name in G else None
assert set(G)==set(res)
assert G['金月  /  Crescent emblem'][1][1]<0
assert G['领结  /  Silk knot'][0][1]>0
out=dict(components=len(res),triangles=n,min=np.min(lo,axis=0).tolist(),max=np.max(hi,axis=0).tolist(),max_error_m=max(res.values()),errors=res)
print('GLB',n,out['min'],out['max'],out['max_error_m'])
json.dump(out,open('work/roundtrip.json','w'),indent=2,ensure_ascii=False)
