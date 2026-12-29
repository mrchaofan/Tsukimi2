import bpy,math,os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
def part(a):exec(compile(open('work/'+a+'.py').read(),a+'.py','exec'),dict(__file__='work/'+a+'.py'))
part('head')
if 'BALD' not in os.environ:part('hair')
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("infinite");scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.24,.23,.25,1)
scene.render.engine='CYCLES';scene.cycles.samples=10;scene.cycles.use_denoising=True;scene.cycles.max_bounces=3
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
scene.render.resolution_x=570;scene.render.resolution_y=610;scene.render.resolution_percentage=100
target=Vector((2,-13,1361))
def aim(obj):obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((380,-500,400),2.7e6,525),((-420,-320,100),7.7e5,600),((-160,470,240),1.6e6,440)]:
    bpy.ops.object.light_add(type='AREA',location=Vector(loc)+target)
    o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o)
bpy.ops.object.camera_add()
cam=bpy.context.object;scene.camera=cam;cam.data.clip_end=5000;cam.data.type='ORTHO';cam.data.ortho_scale=249
for j,a in enumerate([0,43,90]):
    a=math.radians(a);cam.location=target+Vector((math.sin(a)*900,-math.cos(a)*900,0));aim(cam)
    scene.render.filepath=os.path.abspath(f"work/q{j}.png")
    bpy.ops.render.render(write_still=True)
