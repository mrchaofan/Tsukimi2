import bpy,numpy as np,os
ctx=bpy.context
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
minx=999
done=set()
for o in ctx.scene.objects:
 if not o.name.startswith(('长袜','便鞋','鞋底','鞋面','鞍带','沿条','缝线','钱币槽','滚边')):continue
 if o.data in done:continue
 done.add(o.data)
 assert o.type=='MESH'
 m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);v=v.reshape((-1,3))
 x,y,z=v.T;d=smooth((y+26)/90)*smooth((144-z)/52)
 old=38.8+.153*(y+35)
 x-=np.sign(x)*d*(.124*np.minimum(y+26,134)+.104*(abs(x)-old))
 minx=min(minx,abs(x).min())
 m.vertices.foreach_set('co',v.ravel());m.update()
print('Forefoot center clearance',minx,'modified',len(done))
assert minx>1
ctx.view_layer.update()
if os.getenv('SAVE_SHOES'):
 import json
 from mathutils import Vector
 B=json.load(open('work/bounds.json'))
 dep=ctx.evaluated_depsgraph_get()
 for name in B:
  o=ctx.scene.objects[name].evaluated_get(dep)
  a=np.array([tuple(o.matrix_world@Vector(p)) for p in o.bound_box])
  B[name]=[a.min(0).tolist(),a.max(0).tolist()]
 json.dump(B,open('work/bounds.json','w'),indent=2,ensure_ascii=False)
 ctx.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Tsukimi.blend'),compress=True)
