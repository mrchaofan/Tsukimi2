import bpy, math, os, json, numpy as np, time, sys
from mathutils import Vector,Quaternion
from math import sin,cos,pi
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
ctx=bpy.context
pc=bpy.context.preferences
pc.filepaths.save_version=0
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1.
S=1.62/1471
def group(s):
 c=bpy.data.collections.new(s);scene.collection.children.link(c)
 ctx.view_layer.active_layer_collection=ctx.view_layer.layer_collection.children[c.name]
 return c
def put(name,data,col):
 o=bpy.data.objects.new(name,data);col.objects.link(o);return o
def aim(o,t):
 o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def part(name):
 src='work/'+name+'.py';exec(compile(open(src).read(),src,'exec'),dict(__file__=os.path.abspath(src)))
root=put("月見    /    TSUKIMI",None,group('00    /    月见'));root.empty_display_size=.055
root['朝向']='鬼的设定  ·  脸 -Y，躯干和鞋尖 +Y。头身相反。'
root['参考比例']='按 1.62 m 展示，可通过总控调整整体比例。'
root['设计稿']='参考图.png  ·  正面 + 右侧视图'
root['建模']='静态角色 · Studio  /  Blender 5.2'
parts=[]
for index,(name,source) in enumerate([('头部   ·   FACE','head'),('短发与发夹   ·   HAIR','hair'),('水手服   ·   UNIFORM','uniform'),('手与腿鞋   ·   LIMBS','limbs')],1):
 c=group('%02d    /    '%index+name)
 part(source)
 for o in tuple(c.objects):
  if not o.parent:o.parent=root
  parts.append(o)
 print('CREATED',c.name,len(c.objects),flush=True)
root.scale=(S,)*3
ctx.view_layer.update()
# Surface finish and control studio contrast
for m in bpy.data.materials:
 if '制服' in m.name or '领结' in m.name:
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Sheen Weight'].default_value*=.3
  p.inputs['Specular IOR Level'].default_value=.14
 if '夜墨' in m.name:
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Specular IOR Level'].default_value=.295
  p.inputs['Roughness'].default_value=.40
  p.inputs['Sheen Weight'].default_value=.048
  for tex in m.node_tree.nodes:
   if tex.type=='TEX_IMAGE':m.node_tree.nodes.active=tex
 if '肌理' in m.name or '颈侧' in m.name or '素肌' in m.name:
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Subsurface Weight'].default_value=.09
  p.inputs['Subsurface Scale'].default_value=.0025
  p.inputs['Specular IOR Level'].default_value=.26
  p.inputs['Roughness'].default_value=.48
# Sanity check evaluated geometry, unmodified default pose
def bounds():
 dep=ctx.evaluated_depsgraph_get(); res={}
 for o in parts:
  ev=o.evaluated_get(dep)
  a=np.array([tuple(ev.matrix_world @ Vector(p)) for p in ev.bound_box]);lo=a.min(0);hi=a.max(0)
  assert np.isfinite(a).all() and not o.animation_data and not o.data.animation_data
  res[o.name]=[lo.tolist(),hi.tolist()]
 return res
B=bounds()
json.dump(B,open('work/bounds.json','w'),ensure_ascii=False,indent=1)
print('CHARACTER',len(parts),np.array(list(B.values())).min((0,1)),np.array(list(B.values())).max((0,1)),flush=True)
c=group('05    /    影棚   ·   STUDIO')
scene.world=bpy.data.worlds.new("柔灰天光");scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.34,.34,.38,1);bg.inputs[1].default_value=.63
def area(name,loc,t,E,size,col):
 l=bpy.data.lights.new(name,'AREA');l.shape='DISK';l.energy=E;l.size=size;l.color=col
 o=put(name,l,c);o.location=loc;aim(o,t)
area('主光   ·   丝绸',(1.37,-2.35,2.95),(0,0,1.06),117,1.92,(1.,.935,.86))
area('柔光   ·   雾',(-1.55,-1.12,1.85),(0,0,.96),59,2.15,(.84,.90,1.))
area('柔光   ·   绯',(1.25,1.85,2.15),(0,0,1.15),86,1.6,(1.,.901,.81))
area('轮廓   ·   月白',(-.85,.88,2.38),(0,0,1.14),81,1.05,(.89,.91,1))
area('地面柔光',(.3,-1.1,.51),(0,0,.12),21,1.5,(1.,.96,.94))
area('眼神光',(-.55,-1.04,1.9),(0,-.05,1.51),7.5,.34,(1.,.94,.9))
# Matte cyclorama with 2m fillet on each side
neutral=bpy.data.materials.new('暖灰影棚');neutral.use_nodes=True
p=neutral.node_tree.nodes.get('Principled BSDF')
p.inputs['Base Color'].default_value=(.42,.405,.445,1);p.inputs['Roughness'].default_value=1.
p.inputs['Emission Color'].default_value=(.345,.328,.357,1);p.inputs['Emission Strength'].default_value=.64
nodes=neutral.node_tree.nodes;links=neutral.node_tree.links
lp=nodes.new('ShaderNodeLightPath');lp.location=(-600,-240)
mul=nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-330,-300);mul.inputs[1].default_value=1.6
geo=nodes.new('ShaderNodeNewGeometry');geo.location=(-1040,-510)
dist=nodes.new('ShaderNodeVectorMath');dist.operation='LENGTH';dist.location=(-835,-510)
ramp=nodes.new('ShaderNodeMapRange');ramp.location=(-600,-510);ramp.interpolation_type='SMOOTHSTEP'
for a,bv in [('From Min',.02),('From Max',.63),('To Min',.28),('To Max',1.60)]:ramp.inputs[a].default_value=bv
links.new(geo.outputs['Position'],dist.inputs[0]);links.new(dist.outputs['Value'],ramp.inputs['Value'])
links.new(ramp.outputs['Result'],mul.inputs[1]);links.new(lp.outputs['Is Camera Ray'],mul.inputs[0]);links.new(mul.outputs[0],p.inputs['Emission Strength'])

n=96
path=[(r,-.0004) for r in (.33,.7,1.1,1.5,1.8,1.92)]+[(1.92+1.5*math.sin(t),1.4996-1.5*math.cos(t)) for t in np.linspace(.04,pi*.5,36)]+[(3.42,4.)]
v=[(r*sin(j*2*pi/n),r*cos(j*2*pi/n),z) for r,z in path for j in range(n)]
f=[tuple(reversed(range(n)))]
for i in range(len(path)-1):
 for j in range(n):
  a=i*n+j;b=i*n+(j+1)%n;f.append((a,b,b+n,a+n))
m=bpy.data.meshes.new('弧形背景');m.from_pydata(v,[],f);m.update()
for poly in m.polygons:poly.use_smooth=True
floor=put('无缝纸   /   灰紫',m,c);floor.data.materials.append(neutral)
cams=group('06    /    镜头   ·   CAMERAS')
def camera(name,theta,t,scale,height=0):
 cam=bpy.data.cameras.new(name);cam.type='ORTHO';cam.ortho_scale=scale;cam.clip_start=.01;cam.clip_end=100
 o=put(name,cam,cams);ang=math.radians(theta)
 o.location=Vector(t)+Vector((1.7*sin(ang),-1.7*cos(ang),height*.425));aim(o,t);return o
front=camera('A    正视    /    月牙',0,(0,0,.812),1.773,.2)
side=camera('B    侧视    /    发夹',90,(0,.006,.812),1.773,.2)
back=camera('C    后视    /    领巾',180,(0,0,.812),1.773,.2)
three=camera('D    斜侧    /    三分之四',38,(0,0,.807),1.773,.225)
detail=camera('E    肖像    /    发饰',26,(0,-.001,1.42),.459,.18)
face=camera('F    面容    /    正视',0,(0,0,1.504),.28)
opposite=camera('G    反侧    /    丝带',-121,(0,0,.81),1.773,.23)
scene.camera=front
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.max_bounces=5;scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.025
scene.render.resolution_x=1080;scene.render.resolution_y=2160;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.render.filepath='//Tsukimi.png'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.67
# layout for opening the .blend
ctx.view_layer.active_layer_collection=ctx.view_layer.layer_collection
bpy.ops.object.select_all(action='DESELECT')
ctx.view_layer.objects.active=root
for o in list(c.objects)+list(cams.objects):o.hide_set(True)
for scr in bpy.data.screens:
 for a in scr.areas:
  if a.type=='VIEW_3D':
   space=a.spaces.active;space.overlay.show_overlays=False;space.clip_start=.004;space.clip_end=100
   region=space.region_3d;region.view_perspective='ORTHO';region.view_distance=2.45
   region.view_location=(0,0,.81);region.view_rotation=Quaternion((0,0,1),.19) @ Quaternion((1,0,0),pi/2)
   space.shading.type='SOLID';space.shading.light='STUDIO';space.shading.color_type='TEXTURE'
   space.shading.show_cavity=True;space.shading.cavity_type='WORLD';space.shading.curvature_ridge_factor=.25
scene['用途']='静态模型 | 头身反向是角色设定'
scene['表面']='衣装细节为独立网格，眉睫为曲线，发丝为网格。'
scene['资产来源']='Blender Studio · Human Base Meshes 1.4.1 · CC0 / GEO-head_animation_realistic, fitted and modified'
for screen in bpy.data.screens:
 for area in screen.areas:
  for space in area.spaces:
   if space.type=='FILE_BROWSER' and space.params:
    space.params.directory=b'//'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Tsukimi.blend'),compress=True)
if os.getenv('FAST'):
 for o in list(c.objects)+list(cams.objects):o.hide_set(False)
 for i,cam in enumerate([front,side,back,detail,three,opposite]):
  scene.camera=cam;scene.render.resolution_x=440 if cam!=detail else 704;scene.render.resolution_y=960 if cam!=detail else 800;scene.cycles.samples=5
  scene.render.filepath=os.path.abspath(f'work/p{i}.png')
  bpy.ops.render.render(write_still=True)
