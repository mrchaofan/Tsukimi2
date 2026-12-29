import bpy,os
sc=bpy.context.scene
for o in sc.objects:
 if o.type=='LIGHT':
  lt=o.data
  if '地面柔光' in o.name:lt.energy=6;lt.size=.75
  if '轮廓' in o.name:lt.energy*=.8
  if '主光' in o.name:lt.energy*=1.05;lt.size*=.83
  if '眼神光' in o.name:lt.energy*=.92
  if '柔光   ·   雾' in o.name:lt.energy*=.59
  if '柔光   ·   绯' in o.name:lt.energy*=.78
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.43
for m in bpy.data.materials:
 if not m.node_tree:continue
 p=m.node_tree.nodes.get('Principled BSDF')
 if '制服' in m.name and any(n in m.name for n in ['Midnight','Pleated','Bound']):
  c=list(p.inputs['Base Color'].default_value);c[:3]=[c[i]*[.67,.64,.59][i] for i in range(3)]
  m.diffuse_color=tuple(c);p.inputs['Base Color'].default_value=tuple(c);p.inputs['Sheen Weight'].default_value=.012
 if '肌理' in m.name or '耳廓' in m.name or '素肌' in m.name:p.inputs['Specular IOR Level'].default_value=.21
 if '暖灰影棚' in m.name:
  for nd in m.node_tree.nodes:
   if nd.type=='MAP_RANGE':
    nd.inputs['To Max'].default_value=1.76
    nd.inputs['To Min'].default_value=.72
    nd.inputs['From Max'].default_value=.8
sc.view_settings.exposure=-.73
if os.getenv('SAVETUNE'):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Tsukimi.blend'),compress=True)
else:
 sc.cycles.samples=7
 for i,k in enumerate('AEBC'):
  sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(k))
  sc.render.resolution_x=560 if i!=1 else 800
  sc.render.resolution_y=1180 if i!=1 else 900
  sc.render.filepath=os.path.abspath('work/tune'+k+'.png')
  bpy.ops.render.render(write_still=True)
