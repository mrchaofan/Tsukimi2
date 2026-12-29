import bpy
p='work/limbs.py'
s=open(p).read().replace('-2.1 if rows','-3.0 if rows').replace('shift=6.15-3.95*q','')
for v in ('.90','.84','.79','.74'):
 t=s.replace('remesh_voxel_size=.87','remesh_voxel_size='+v)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 exec(t.split('for sign in (1,-1):')[0]+'\nhand()\n',{})
 d=next(o.data for o in bpy.context.scene.objects if o.name.startswith('手 ·'))
 if len(d.vertices)-len(d.edges)+len(d.polygons)==2:
  print('VoX',v)
  open(p,'w').write(t)
  break
