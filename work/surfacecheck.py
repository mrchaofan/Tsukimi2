import bpy,numpy as np,json,os
def read():
 d=bpy.context.evaluated_depsgraph_get()
 res={}
 for ob in bpy.context.scene.objects:
  if ob.type not in ['MESH','CURVE'] or ob.parent is None:continue
  e=ob.evaluated_get(d);m=e.to_mesh();v=np.zeros(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v)
  M=np.array(e.matrix_world)
  xyz=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
  assert np.isfinite(xyz).all()
  res[ob.name.split(' / export')[0]]=[len(m.loop_triangles),np.vstack([xyz.min(0),xyz.max(0)]),xyz]
  e.to_mesh_clear()
 return res
a=read()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('Tsukimi.glb'))
bpy.context.view_layer.update()
b=read();assert set(a)==set(b) and len(a)==96
import mathutils
def diff(key):
 s,t=a[key],b[key]
 assert s[0]==t[0]
 return float(abs(s[1]-t[1]).max())
errors={k:diff(k) for k in a}
print('evaluated extrema max',max(errors.values()),len(a),len(b))
assert max(errors.values())<1e-5
np.savez('work/ts_v.npz',**{'a'+k:v[2] for k,v in a.items()},**{'b'+k:v[2] for k,v in b.items()})
json.dump(errors,open('work/evaluated.json','w'),ensure_ascii=False,indent=2)
