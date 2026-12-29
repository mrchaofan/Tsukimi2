import bpy,math,os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
exec(open('work/limbs.py').read(),{})
if not len(bpy.context.scene.objects):exec(open('work/limbs.py').read()+'\nfor sign in [-1,1]:\n    shank(); stocking(); shoe()\n',{})
w=bpy.data.worlds.new('Backdrop')
w.use_nodes=True
w.node_tree.nodes.get("Background").inputs[0].default_value=(.45,.45,.49,1)
w.node_tree.nodes.get("Background").inputs[1].default_value=.94
scene.world=w
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.render.film_transparent=False
scene.view_settings.view_transform='Standard'
for pos,en,size in [((-800,-600,1800),1.35e7,1300),((1200,850,1500),1.55e7,930),((190,-850,1350),2e6,450)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    l=bpy.context.object;l.data.energy=en;l.data.shape='DISK';l.data.size=size
    l.rotation_euler=(Vector((0,0,340))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add()
cam=bpy.context.object;scene.camera=cam
cam.data.type='ORTHO'
cam.data.clip_end=10000
views=[('shoe',(40,36,68),(1.6,1,.65),300,800,550),('back',(0,-7,60),(.1,-2,.1),245,620,380),('sock',(0,0,390),(0,-1,0),860,320,940),('hand',(181,20,712),(1,0,.2),180,410,660),('hpalm',(181,20,712),(-1,-.75,.18),180,410,660),('hfront',(181,20,712),(.1,-1,0),180,410,660),('side',(0,30,80),(1,0,0),300,800,480)]
for name,target,vec,scale,w,h in views:
    if name not in os.getenv('LTEST','shoe back sock hand hpalm hfront side').split():continue
    cam.location=Vector(target)+Vector(vec).normalized()*2300
    cam.rotation_euler=(-Vector(vec)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    scene.render.resolution_percentage=100;scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath('work/limbs_'+name+'.png')
    bpy.ops.render.render(write_still=True)
