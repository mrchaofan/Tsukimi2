import bpy,math,random,json,numpy as np,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
rng=random.Random(29)
def mat(name,rgb,rough=.52,spec=.2,tex=None):
 m=bpy.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF']; m.diffuse_color=tuple(((i/255+.055)/1.055)**2.4 for i in rgb)+(1.,)
 p.inputs["Base Color"].default_value=m.diffuse_color
 p.inputs["Roughness"].default_value=rough;p.inputs['Specular IOR Level'].default_value=spec
 if tex:
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.location=(-450,300)
  im=bpy.data.images.load(os.path.abspath('work/'+tex+'.png'));im.pack()
  for packed in im.packed_files: packed.filepath='//work/'+tex+'.png'
  t.image=im;t.extension='EXTEND';m.node_tree.nodes.active=t
  m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
 return m
def obj(name,v,f,mats,uv):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
 for m in mats:mesh.materials.append(m)
 lyr=mesh.uv_layers.new(name='UVMap')
 for l in mesh.loops:lyr.data[l.index].uv=uv[l.vertex_index]
 for p in mesh.polygons:p.use_smooth=True
 return ob
skin=mat('肌理 • 珍珠粉',(230,192,176),.52,.225,'skin')
neck=mat('耳廓与颈侧',(230,192,176),.54,.22,'helix')
eye=mat('琥珀 • 角膜与虹膜',(59,42,33),.22,.285,'iris')
file=json.load(open('work/head.json'));v=np.array(file['v']);f=file['faces']
uv=[((x-1.8+102.4)/204.8,1-(z-10)/256) for x,y,z in v]
v[:,2]=1480-v[:,2]
head=obj('01   月见  ·  面部与颈线',v.tolist(),f,[skin,neck],uv)
for p in head.data.polygons:
 if p.center.y>-44:
  p.material_index=1
  for li in p.loop_indices:
   x,y,z=v[head.data.loops[li].vertex_index]
   head.data.uv_layers.active.data[li].uv=((y+62)/102.4,1-(1480-z+9-80)/102.4)
mod=head.modifiers.new('肌肤细分','SUBSURF');mod.levels=2;mod.render_levels=2
mod.uv_smooth='PRESERVE_BOUNDARIES'
bpy.context.view_layer.update()
dep=bpy.context.evaluated_depsgraph_get()
tree=BVHTree.FromObject(head,dep)
def surf(x,v):
 h=tree.ray_cast((x,-300,1480-v),(0,1,0))[0]
 return h.y if h else -80
def eye_ball(sign):
 ctr=(1.8+sign*26.3,-77.7,1358.7)
 V=[];F=[];U=[]
 n=80
 for i in range(1,49):
  t=math.pi*i/49;st=math.sin(t)
  for j in range(n):
   a=math.pi*2*j/n;x=16.15*st*math.cos(a);z=14.9*st*math.sin(a);y=-15.53*math.cos(t)
   V.append([ctr[0]+x,ctr[1]+y,ctr[2]+z]);U.append((.5+x*21/768,.5+z*21/768))
   if i>1:
    k=(i-2)*n+j;l=(i-2)*n+(j+1)%n
    F.append([k,k+n,l+n,l])
 for i in range(2):
  V.append([ctr[0],ctr[1]+15.53*(-1 if not i else 1),ctr[2]]);U.append((.5,.5))
  for j in range(n):
   a=i*47*n+j;b=i*47*n+(j+1)%n; F.append([len(V)-1,a,b] if not i else [len(V)-1,b,a])
 return obj('眼球  ·  '+('左' if sign>0 else '右'),V,F,[eye],U)
browM=mat('黛眉',(65,46,41),.61,.1);lash=mat('睫毛',(25,17,17),.44,.15)
def groom(name,material):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=1;cu.bevel_resolution=0;cu.use_fill_caps=True
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);o.data.materials.append(material)
 return cu
def stroke(cu,pts,radii):
 spl=cu.splines.new('POLY');spl.points.add(len(pts)-1)
 for p,(x,y,v),r in zip(spl.points,pts,radii):p.co=(x,y,1480-v,1);p.radius=r
for sign in [-1,1]:
 eye_ball(sign);side='左' if sign>0 else '右'
 brow=groom('纤眉  ·  '+side,browM)
 for j in range(134):
  t=rng.random();x=11+34*t;v0=np.interp(x,[10,16,25,31,36,40,46,49],[108,107,105.5,104.7,104.6,105,107,108])
  h=rng.uniform(-1.5,2.3)*(1-t**4);dx=(2+4*t)*rng.uniform(.7,1.26);dz=-3+4.6*t
  pts=[]
  for k in [0,.28,.6,1]:
   u=1.8+sign*(x+dx*k);v1=v0+h+dz*k-.6*math.sin(k*math.pi)
   pts.append([u,surf(u,v1)-.12-.18*math.sin(k*math.pi),v1])
  stroke(brow,pts,[.06,.076,.055,.012])
 for upper in [0,1]:
  la=groom(('上睫  ·  ' if upper else '下睫  ·  ')+side,lash)
  for t in np.linspace(.03,.99,74 if upper else 44):
   t+=rng.uniform(-.008,.008);x=15.1+26.6*t
   u=1.8+sign*x;v0=np.interp(x,[15,18,21,25,29,34,37,42],[124.3,120.9,118.7,117.1,116.9,117.5,119,121.2] if upper else [125.7,126.4,127.2,127.9,127.7,126.6,125.3,121.8])
   v0+=rng.uniform(-.18,.18)+(-.37 if upper else .42)
   v0=122+(v0-122)*.84
   y0=surf(u,v0)
   for n in range(7):
    if y0<-80:break
    v0+=-.24 if upper else .24
    y0=surf(u,v0)
   if y0>-80:continue
   L=rng.uniform(.66,1.25)*(.55+.55*math.sin(t*2.3))*(1 if upper else .54)
   pts=[[u+sign*(t**2*4+.32)*L*k, y0-4.35*k*L,v0+L*(k-2.1*k*k if upper else 2.8*k)] for k in [0,.27,.62,1]]
   stroke(la,pts,[.128,.129,.083,.009] if upper else [.069,.068,.043,.008])
