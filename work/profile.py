import bpy,json,numpy as np
from mathutils import Vector
D=bpy.context.evaluated_depsgraph_get()
rows=np.array([34,60,88,113,135,152,181,232,260,290,315,347,385,406,430,481,504,541,580,620,655,698,731,775,796,825,850,900,947,980,1010,1050,1100,1140,1180,1230,1270,1295,1340,1380,1400,1420,1440,1451,1460])
ends={key:{int(y):[1.e4,-1.e4] for y in rows} for key in ['front','profile']}
s=1.62/1471
for ob in bpy.context.scene.objects:
 if ob.parent is None or ob.type not in ('CURVE','MESH'):continue
 o=ob.evaluated_get(D); m=o.to_mesh()
 v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v)
 v=v.reshape((-1,3));M=np.array(o.matrix_world)
 v=(v@M[:3,:3].T+M[:3,3])/s;v[:,2]=1480-v[:,2]
 e=np.empty(len(m.edges)*2,np.int32);m.edges.foreach_get('vertices',e)
 a,b=v[e[::2]],v[e[1::2]]
 lo=v[:,2].min();hi=v[:,2].max()
 for key,axis,shift,dy in [('front',0,330,0),('profile',1,980,9 if ob.users_collection[0].name[:2] in ['01','02'] else 0)]:
  for row in rows:
   z=row-dy
   if z<lo or z>hi:continue
   ix=(a[:,2]<=z)!=(b[:,2]<=z)
   if not ix.any():continue
   u=a[ix];w=b[ix];x=shift+u[:,axis]+(w[:,axis]-u[:,axis])*(z-u[:,2])/(w[:,2]-u[:,2])
   t=ends[key][int(row)];t[0]=min(t[0],float(x.min()));t[1]=max(t[1],float(x.max()))
 o.to_mesh_clear()
json.dump(ends,open('work/sections.json','w'),indent=2)
