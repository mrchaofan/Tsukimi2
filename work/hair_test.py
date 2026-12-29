import bpy,math,os
from mathutils import Vector
from math import pi,sin,cos
bpy.ops.wm.read_factory_settings(use_empty=True)
module={}
exec(compile(open('work/hair.py').read(),'work/hair.py','exec'),module)
if os.path.exists('work/head.json'):
    import json
    h=json.load(open('work/head.json'))
    V=[(x,y,1480-v) for x,y,v in h['v']]
    m=module["mat"]("skin",(234,187,162),.56)
    ob=module['obj']("fixture",V,h['faces'],[m])
    ob.modifiers.new("sub","SUBSURF").render_levels=2
else:
    m=module["mat"]("skin",(234,187,162),.56)
    V=[];F=[]
    for i,(v,r,f,b) in enumerate([(24,1,-10,-8),(30,32,-44,25),(45,52,-74,43),(65,63,-93,55),(85,67,-102,61),(105,68,-104,63),(120,67,-99,63),(140,64,-102,59),(160,59,-98,47),(180,50,-98,29),(200,33,-95,-14),(210,8,-87,-42),(211,1,-80,-61)]):
        for j in range(64):
            t=j/64*2*pi
            V.append((2+r*sin(t),.5*(f+b)-.5*(b-f)*math.copysign(abs(cos(t))**.87,cos(t)),1480-v))
            if i:
                a=(i-1)*64+j
                x=(i-1)*64+(j+1)%64
                F.append([a,a+64,x+64,x])
    ob=module['obj']("fixture",V,F,[m])
    ob.modifiers.new("sub","SUBSURF").render_levels=2
    def ball(loc,scale):
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc)
        o=bpy.context.object
        o.scale=scale
        o.data.materials.append(m)
        bpy.ops.object.shade_smooth()
    for s in (-1,1):
        ball((2+s*65,-11,1349),(10,15,24))
    ball((2,-9,1250),(39,43,100))
    ball((2,-100,1329),(11,17,13))
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("infinite")
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.55,.54,.55,1)
scene.render.engine='CYCLES'
scene.cycles.samples=int(os.environ.get("N","3"))
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.resolution_x=550
scene.render.resolution_y=550
scene.render.resolution_percentage=100
target=Vector((2,-13,1365))
def aim(obj):obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((430,-500,465),6.8e6,590),((-420,-320,100),2.4e6,680),((-160,470,240),4.2e6,440)]:
    bpy.ops.object.light_add(type='AREA',location=Vector(loc)+target)
    o=bpy.context.object
    o.data.energy=power
    o.data.shape='DISK'
    o.data.size=size
    aim(o)
bpy.ops.object.camera_add()
cam=bpy.context.object
scene.camera=cam
cam.data.clip_end=5000
cam.data.type='ORTHO'
cam.data.ortho_scale=248
for j,a in enumerate([0,90,-65,45][:int(os.environ.get("VIEWS", "4"))]):
    a=math.radians(a)
    cam.location=target+Vector((sin(a)*900,-cos(a)*900,0 if j<2 else 230))
    aim(cam)
    scene.render.filepath=os.path.abspath(f"work/hair_view{j}.png")
    bpy.ops.render.render(write_still=True)
