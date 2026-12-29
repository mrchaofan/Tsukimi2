import bpy,numpy as np,json
for o in bpy.data.objects:
 if o.type=='MESH' and (len(o.data.vertices) in [3242,3307,318] or ('head' in o.name.lower()) or 'eye' in o.name.lower()):
  vs=np.array([v.co[:] for v in o.data.vertices]); print(o.name,o.data.name,len(vs),vs.min(0),vs.max(0),o.scale[:],o.location[:],[(m.type,m.name) for m in o.modifiers],str([k.name for k in o.data.shape_keys.key_blocks]) if o.data.shape_keys else '')
  if len(vs) in [3242,3307,318]:
   json.dump(dict(obj=o.name,v=vs.tolist(),faces=[p.vertices[:] for p in o.data.polygons]),open('work/mesh%d.json'%len(vs),'w'))
