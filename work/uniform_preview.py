import bpy, math, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open('work/uniform.py').read(),{})
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("World");scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.48,.48,.50,1);bg.inputs[1].default_value=.74
scene.render.engine='CYCLES'
scene.cycles.samples=5;scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.render.resolution_x=720;scene.render.resolution_y=880;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def aim(obj,c=(0,0,980)):obj.rotation_euler=(Vector(c)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(location,power,size,color):
    light=bpy.data.lights.new("Light", type='AREA');light.energy=power;light.shape='DISK';light.size=size;light.color=color
    obj=bpy.data.objects.new("Light",light);scene.collection.objects.link(obj)
    obj.location=location;aim(obj)
light((-480,-560,1660),1.25e6,600,(1,.90,.81));light((690,-390,1180),4e5,700,(.83,.89,1));light((120,640,1510),1.45e6,540,(1.,.91,.82));light((-530,100,1100),4e5,500,(.83,.87,1.0))
cam=bpy.data.cameras.new('Camera');cam.type='ORTHO';cam.ortho_scale=740;cam.clip_end=5000
co=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(co);scene.camera=co
for i,loc in enumerate([(0,-1800,970),(1800,0,970),(0,1800,970),(1500,1700,1550)]):
    co.location=loc;aim(co,(0,0,970))
    scene.render.filepath=os.path.abspath('work/uniform_%d.png'%i)
    bpy.ops.render.render(write_still=True)
