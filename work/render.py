import bpy,os,math,sys,json
from mathutils import Vector
sc=bpy.context.scene
sc.render.use_stamp_filename=False
sc.render.engine='CYCLES'
sc.cycles.samples=int(os.getenv('SAMPLES','26'));sc.cycles.adaptive_threshold=.027;sc.cycles.max_bounces=5
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
def render(letter,w,h,out):
 cam=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(letter))
 sc.camera=cam;sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=os.path.abspath(out)
 bpy.ops.render.render(write_still=True)
if 'GREY' not in os.environ:
 for tag in os.getenv('TAGS','ABCEDF').strip():
  if tag=='E':render('E',1440,1650,'肖像.png')
  elif tag=='F':render('F',940,960,'work/face_final.png')
  else:render(tag,890,2048,'work/view_'+tag+'.png')
else:
 clay=bpy.data.materials.new('灰模');clay.use_nodes=True;p=clay.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.36,.34,.32,1);p.inputs['Roughness'].default_value=.61
 for obj in sc.objects:
  if obj.type in ('MESH','CURVE') and obj.parent:
   for slot in obj.material_slots:slot.material=clay
 sc.cycles.samples=9
 for tag in 'AB':render(tag,630,1460,'work/clay_'+tag+'.png')
 for tag in 'FE':render(tag,700,762,'work/clay_'+tag+'.png')
