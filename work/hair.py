"""Parted short bob for the reverse sailor. Coordinates use the frontal plate as a ruler."""
import bpy, math, random, numpy as np
from mathutils import Vector
from math import pi,sin,cos,sqrt
rng=random.Random(382172)
def linear(c):
    f=c/255.
    return f/12.92 if f<=0.04045 else ((f+0.055)/1.055)**2.4
def mat(name,color,rough=.43,spec=.16,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    m.diffuse_color=tuple(linear(i) for i in color)+(1,)
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Specular IOR Level'].default_value=spec
    p.inputs['Metallic'].default_value=metal
    return m
bulk_mat=mat("夜墨 · 发丝纹理",(24,21,24),.43,.125)
lining=mat("夜墨 · 内层",(17,14,17),.53,.1)
strand_mats=[mat("夜墨 · 乌丝",(17,14,17),.43,.13), mat("夜墨 · 墨棕",(27,23,25),.41,.16), mat("夜墨 · 柔光",(38,32,34),.44,.18), mat("夜墨 · 边缘",(52,42,40),.45,.145)]
pinmat=mat("月光 · 香槟金",(243,211,149),.27,.5,.64)
pinmat2=mat("月光 · 发夹背片",(95,70,43),.38,.5,.62)
# Bake subtle tonal striations into the UV flow. The round geometry handles the wider locks.
def hairtex():
    R=np.random.default_rng(39703)
    w,h=2048,512
    v,u=np.mgrid[0:h,0:w].astype('f')
    u+=2.8*np.sin(v*.009+u*.024)+2*np.sin(v*.019+u*.013)+.44*np.cos(v*.034+u*.092)
    def value(scale):
        vals=R.normal(0,1,int(w/scale)+1)
        return np.interp(u,np.arange(len(vals))*scale,vals,period=w)
    sh=23+value(45)*2.9+value(12)*2.2+value(3)*2.5+value(1.42)*4.0+1.8*np.sin(.027*u+.033*v)
    sh=np.clip(sh,8,49)
    alpha=np.ones_like(sh)
    ar=np.stack([sh,sh*.905,sh*.955,alpha*255],-1)/255
    img=bpy.data.images.new("夜墨 · 丝缕 2048",width=w,height=h,alpha=False)
    img.colorspace_settings.name='sRGB'
    img.pixels.foreach_set(ar.astype('f').ravel())
    img.pack()
    nd=bulk_mat.node_tree.nodes
    tex=nd.new('ShaderNodeTexImage')
    tex.image=img
    tex.location=(-530,330)
    links=bulk_mat.node_tree.links
    p=nd.get('Principled BSDF')
    links.new(tex.outputs['Color'],p.inputs['Base Color'])
    bm=nd.new("ShaderNodeBump")
    bm.location=(-240,-100)
    bm.inputs['Strength'].default_value=.26
    bm.inputs['Distance'].default_value=4.5
    links.new(tex.outputs["Color"],bm.inputs['Height'])
    links.new(bm.outputs['Normal'],p.inputs['Normal'])
hairtex()
def obj(name,V,F,materials,indices=None,uv=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(V,[],F)
    for m in materials: me.materials.append(m)
    if indices is not None: me.polygons.foreach_set('material_index',np.asarray(indices,np.int32))
    if uv is not None:
        uvmap=me.uv_layers.new(name="Hair flow")
        q=np.empty(len(me.loops),dtype=np.int32)
        me.loops.foreach_get("vertex_index",q)
        uvmap.data.foreach_set('uv',np.asarray(uv,np.float32)[q].ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(F),np.bool_))
    me.update()
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    return ob
# Continuous Catmull-Rom patches, one axis across the hair and one from the part to the cut.
# Coordinates relative to X=2, Y=0, and the upper edge of the portrait.
body=np.array([
[(0,-55,20),(19,-52,16),(39,-39,26),(57,-24,49),(68,-13,77),(72,-3,108),(73,2,144),(68,0,176),(59,-8,198),(40,-26,211)],
[(0,-45,15),(21,-40,12),(42,-29,21),(61,-17,43),(73,-6,72),(80,2,109),(83,7,145),(80,6,177),(68,0,201),(43,-15,216)],
[(0,-34,13),(21,-29,10),(44,-18,19),(65,-3,42),(78,9,72),(86,14,109),(89,18,145),(86,19,176),(74,14,201),(49,4,219)],
[(0,-23,12),(23,-17,9),(45,-5,18),(66,10,41),(77,24,71),(83,34,109),(86,39,145),(84,39,177),(71,35,201),(49,26,218)],
[(0,-13,11),(22,-5,10),(43,10,21),(61,28,44),(70,42,72),(74,54,109),(77,59,145),(74,58,177),(60,54,201),(40,43,218)],
[(0,-5,11),(18,6,11),(36,23,23),(50,40,45),(56,57,72),(58,68,109),(59,73,145),(56,73,177),(47,68,200),(32,54,218)],
[(0,0,10),(13,13,13),(26,32,26),(34,50,48),(37,65,74),(39,76,109),(40,81,145),(38,81,177),(31,76,200),(22,62,218)],
[(0,3,10),(7,19,15),(12,38,29),(17,55,50),(19,70,75),(19,81,109),(20,85,145),(19,85,177),(15,80,200),(10,66,218)],
[(0,4,10),(0,21,16),(0,40,30),(0,57,51),(0,72,76),(0,82,109),(0,86,145),(0,86,177),(0,81,200),(0,67,218)]
],dtype=float)
fore=np.array([
[(0,-94,55),(11,-94,55),(24,-90,61),(35,-82,73),(45,-70,91),(53,-56,109),(59,-43,119),(63,-32,118),(64,-22,112),(64,-1,105)],
[(0,-90,45),(14,-92,44),(28,-87,52),(42,-79,65),(53,-67,84),(61,-53,101),(64,-38,112),(65,-27,113),(66,-16,108),(66,4,108)],
[(0,-86,38),(18,-87,36),(34,-82,45),(48,-73,58),(58,-61,78),(65,-48,95),(68,-34,104),(69,-22,107),(68,-12,106),(67,4,109)],
[(0,-80,32),(20,-81,30),(37,-76,39),(51,-67,53),(61,-55,70),(68,-42,87),(71,-28,99),(71,-17,106),(70,-8,108),(68,6,113)],
[(0,-74,28),(21,-74,25),(38,-68,34),(53,-58,48),(64,-47,64),(70,-35,82),(72,-23,96),(72,-12,106),(71,-4,113),(70,8,123)],
[(0,-67,24),(20,-66,21),(39,-60,30),(55,-49,45),(64,-37,63),(70,-26,80),(73,-15,96),(73,-6,112),(72,2,127),(70,8,146)],
[(0,-60,21),(20,-58,18),(40,-50,28),(56,-37,46),(66,-24,68),(72,-13,92),(74,-5,115),(74,0,139),(72,2,165),(60,-4,191)],
body[0]
],dtype=float)
# Use the first span as a return into the hairline. Cap the parted surface only at the actual roots.
def sample(A,u):
    i=np.clip(np.asarray(u,dtype=int),0,A.shape[0]-2)
    a=A[np.maximum(i-1,0)]; b=A[i]; c=A[i+1]; d=A[np.minimum(i+2,A.shape[0]-1)]
    t=np.asarray(u-i)[...,None]
    return b+t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))*.5
def evalpatch(A,u,t):
    i=max(0,min(int(u),len(A)-2))
    f=u-i
    a,b,c,d=A[max(i-1,0)],A[i],A[i+1],A[min(i+2,len(A)-1)]
    return sample(b+f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))*.5,t)
def patch(A,u,t,s,extra=0.):
    pt=evalpatch(A,u,t)
    x,y,v=pt.T
    # outward radial field
    out=np.stack((x,(y+7)*.9,np.minimum(0,v-87)),axis=-1)
    out/=np.maximum(1.,np.linalg.norm(out,axis=-1,keepdims=True))
    wave=u+.04*np.sin(1.4*t+u*4+s)+.03*np.sin(t*2+u)
    k=1.15 if A is body else .65
    bulge=k*(.64*np.sin(wave*14+s)+.32*np.sin(wave*23.1-s)+.23*np.sin(wave*41+.7))
    envelope=(1.-np.exp(-t*1.35))*min(u*3,(len(A)-1-u)*4,1.)
    pt+=out*((bulge*envelope+extra)[...,None])
    if A is body:
        pt[...,2]+=np.power(t/9,9)*(.65*envelope*np.sin(14*u+s)+.49*envelope*np.sin(19.7*u)+.2*np.sin(38*u)-2.5)
    root=np.exp(-(pt[...,0]/9.)**2)*np.clip((34-pt[...,1])/19.,0,1)
    pt[...,2]+=root*(.65+.52*np.sin(.44*pt[...,1]))
    pt[...,0]=2+s*pt[...,0]+root*(.86*np.sin(.26*pt[...,1])+.29*np.sin(.91*pt[...,1]))
    pt[...,2]=1480-pt[...,2]
    return pt
def shell(A,s,nu,nv,name):
    V=[]; F=[];uv=[]
    for i in range(nu+1):
        u=i/nu*(len(A)-1)
        t=np.linspace(0,9,nv+1)
        p=patch(A,u,t,s)
        V.extend(p.tolist())
        uv.extend([(i/nu*(.9 if A is body else .61)+.03*s+.0022*sin(j*.13+u*6),j/nv) for j in range(nv+1)])
        if i:
            for j in range(nv):
                a=(i-1)*(nv+1)+j; b=a+nv+1
                f=[a,a+1,b+1,b]
                F.append(f if s==1 else f[::-1])
    ob=obj(name,V,F,[bulk_mat,lining],uv=uv)
    m=ob.modifiers.new("内层","SOLIDIFY")
    m.offset=-1
    m.thickness=2.3 if A is body else 1.2
    m.material_offset=1
    return ob
for s,side in ((1,"发夹侧"),(-1,"散发侧")):
    shell(body,s,180,40,"短发 · "+side)
    panel=shell(fore,s,108,30,"分缝 · "+side)
    if s>0: patch_obj=panel
# Fine locks are tapered tube geometry with editable centerline samples.
class Strands:
    def __init__(self): self.verts=[];self.faces=[];self.indices=[]
    def add(self,pts,width,color,steps=3,ref=(0,1,0)):
        start=len(self.verts)
        pts=np.array(pts,float)
        tang=np.gradient(pts,axis=0)
        tang/=np.maximum(1e-6,np.linalg.norm(tang,axis=-1,keepdims=True))
        e=np.cross(tang,ref)
        e/=np.maximum(1e-6,np.linalg.norm(e,axis=-1,keepdims=True))
        f=np.cross(tang,e)
        phi=np.arange(steps)*2*pi/steps
        grid=pts[:,None,:]+(np.cos(phi)[None,:,None]*e[:,None,:]+np.sin(phi)[None,:,None]*f[:,None,:])*np.broadcast_to(width,(len(pts),))[:,None,None]
        self.verts.extend(grid.reshape(-1,3).tolist())
        for i in range(len(pts)-1):
            for j in range(steps):
                a=start+i*steps+j
                b=start+i*steps+(j+1)%steps
                self.faces.append([a,b,b+steps,a+steps]);self.indices.append(color)
        end=start+(len(pts)-1)*steps
        self.faces.extend([list(reversed(range(start,start+steps))),list(range(end,end+steps))])
        self.indices.extend([color,color])
    def finish(self,name,mats=strand_mats):
        return obj(name,self.verts,self.faces,mats,self.indices)
R=rng.uniform
def c():
    q=rng.random()
    return 0 if q<.48 else 1 if q<.84 else 2 if q<.975 else 3
for s,side in ((1,"发夹侧"),(-1,"散发侧")):
    hair=Strands()
    for A,n,count in ((body,250,24),(fore,90,19)):
        for i in range(n):
            u=(i+.8)/(n+1)*(len(A)-1)
            q=rng.random()
            fly=q<.175
            t=np.linspace(.03,R(8.72,9.34 if fly else 9.17),count)
            amp=R(1.9,6.7) if fly else R(.28,1.7)
            extra=-.85*np.exp(-2*t)+(amp+.54*np.sin(t*R(1.,2.)+R(0,6.28)))*(1-np.exp(-t))-.9*(t/9)**10
            p=patch(A,u,t,s,extra)
            width=R(.048,.11) if fly else R(.08,.19)
            hair.add(p,width*np.maximum(.04,1-(t/t[-1])**5),c(),3,(0,0,1) if A is fore else (0,1,0))
    for i in range(315):
        u=(i+R(.2,.8))/315*8
        t=np.linspace(R(6.8,7.85),R(9.18,9.37)+.13*sin(u*14+s),8)
        a=(t-t[0])/(t[-1]-t[0])
        extra=R(-1.8,2.1)-.8+np.sin(pi*a)*R(.1,1.7)
        p=patch(body,u,t,s,extra)
        hair.add(p,R(.36,.92)*np.maximum(.018,1-a**2.7),c(),3,(0,0,1))
    for i in range(82):
        A=body if i<29 else fore
        u=R(.05,4.65 if A is body else 6.9)
        t=np.linspace(.002,R(.86,1.8),10)
        a=t/t[-1]
        extra=-1.5+R(1.85,4.25)*np.sin(a*pi)
        p=patch(A,u,t,s,extra)
        p[:,0]-=s*R(-.2,3.1)*(1-a)**3
        p[:,1]+=R(-2,2)*np.sin(a*pi)
        hair.add(p,R(.12,.28)*np.maximum(.07,1-a**3.4),c(),3,(0,1,0))
    hair.finish("浮丝 · "+side)
# A few separate strands for each translucent fringe lock.
def spray(group,guide,count,spread,width,length=2.5,steps=17,ref=(1,0,0)):
    guide=np.asarray(guide,dtype='f')
    for i in range(count):
        n=len(guide)
        t=np.linspace(0,n-1,steps)
        d=guide.copy()
        s=np.asarray(spread)
        d+=(np.array([R(-1,1),R(-1,1),R(-1,1)])+np.random.default_rng(rng.randrange(90000)).normal(0,.17,(n,3)))*s
        d[-1,2]+=R(-length,length)
        d[-2,2]+=(d[-1,2]-guide[-1,2])*.55
        pts=sample(d,t)
        pts[:,0]+=2
        pts[:,2]=1480-pts[:,2]
        g=np.linspace(0.,1.,steps)
        w=width*R(.65,1.38)*np.maximum(.025,(1-g**2.7)**.8)
        group.add(pts,w,c(),4 if width>.23 else 3,ref)
fr=Strands()
for x,num,w in [(-11,7,2.0),(-6,4,1.5),(-2,4,1.25),(2.5,6,1.7),(7,7,1.6),(11.5,7,2.1),(15,3,1.6)]:
    spray(fr,[(x*.14,-83,40),(x*.55,-96,49),(x*.85,-105,65),(x*1.08,-111,85),(x*1.06,-110,103),(x*.89-3,-105,113)],num,(w,2.1,.7),.265,3.5)
spray(fr,[(-5,-87,40),(-13,-97,54),(-24,-105,75),(-33,-102,99),(-42,-89,120)],8,(2.1,2.4,1),.235,9)
spray(fr,[(6,-88,42),(21,-96,59),(30,-99,79),(42,-94,105),(53,-77,130)],9,(2.4,2,1),.28,8)
spray(fr,[(-2,-83,40),(-3,-94,49),(-3,-103,65),(-2,-108,85),(-2,-108,103),(-6,-104,111)],29,(15.,2.5,.95),.143,4.)
fr.finish("空气刘海 · 眉间")
# Sweep asymmetric temple locks past the ears.
for s in (-1,1):
    B=Strands()
    def lock(p,*args):
        p=np.array(p,float)
        if s>0:
            fall=np.exp(-((p[:,2]-105)/31)**2)*np.clip((-p[:,1]-60)/20,0,1)
            p[:,1]+=5*fall
            p[:,0]+=1.3*fall
        p[:,0]*=s
        spray(B,p,*args,ref=(1,0,0))
    lock([(3,-81,35),(19,-94,47),(32,-99,66),(39,-97,84),(48,-88,104),(56,-74,124),(61,-57,135)],33 if s==1 else 45,(4.,3.,1.2),.45,7)
    lock([(3,-79,30),(18,-90,40),(30,-94,56),(39,-92,76),(47,-85,96),(54,-72,112),(60,-57,127)],28,(3.6,3.1,1.2),.32,6)
    lock([(6,-80,32),(24,-92,45),(34,-93,61),(44,-89,79),(51,-81,96),(57,-71,112),(62,-56,131)],26,(3.4,4.,1.3),.27,8)
    lock([(12,-83,37),(28,-89,46),(43,-83,64),(53,-74,85),(60,-62,106),(64,-50,123),(64,-40,145)],20,(2.5,3.5,1),.27,10)
    lock([(28,-76,46),(42,-76,63),(53,-70,79),(60,-58,99),(62,-49,117),(63,-43,137),(61,-41,156)],17,(2.,3.,1.),.29,8.)
    lock([(48,-63,88),(54,-59,99),(59,-51,115),(62,-42,138),(62,-40,157),(59,-46,179)],9,(1.5,2.3,.9),.30,10)
    lock([(51,-64,90),(57,-56,106),(62,-48,123),(65,-40,140),(66,-36,159)],8,(1.9,3.,1.),.25,8)
    lock([(24,-76,44),(40,-81,56),(51,-75,75),(59,-64,93),(64,-49,111),(66,-38,131)],28,(3.2,3.,1.1),.22,9)
    lock([(15,-76,41),(36,-76,55),(49,-75,77),(59,-63,95),(63,-51,111),(64,-39,120),(67,-26,118)],28,(2.4,2.7,1.),.34,4)
    lock([(25,-73,42),(41,-77,57),(52,-71,76),(60,-61,96),(64,-50,111),(65,-37,117),(67,-25,116)],13,(2.8,2.,1.),.20,4)
    if s<0:
        lock([(21,-79,36),(35,-84,50),(49,-82,68),(58,-74,89),(64,-65,111),(67,-59,130),(66,-47,155),(58,-49,188)],48,(3.,6.,1.),.43,9)
        lock([(13,-72,27),(41,-69,42),(57,-61,67),(66,-53,94),(71,-38,121),(74,-32,152),(67,-36,183),(54,-48,204)],37,(4.,6.,1.),.46,6)
        lock([(12,-67,23),(39,-67,39),(57,-53,62),(68,-40,94),(73,-31,123),(76,-26,152),(73,-28,183),(57,-37,208)],35,(3.2,4.,1.),.52,7)
        lock([(5,-78,38),(23,-90,48),(37,-95,64),(45,-92,88),(55,-82,108),(61,-70,138),(61,-58,160)],37,(4.,4.0,1.1),.4,8)
        lock([(9,-59,25),(31,-73,39),(48,-73,61),(60,-62,88),(66,-51,111),(68,-44,139),(69,-43,168),(61,-47,193),(41,-53,210)],36,(3.8,5.,1.2),.49,6)
    lock([(73,7,142),(71,6,165),(65,1,185),(55,-10,201),(37,-27,211)],21,(3.,4.,2.),.28,4.5)
    B.finish("鬓角 · "+("左" if s>0 else "右"))
# Pins fitted across the tucked temple.
pins=Strands()
for seed in ([(53,-50,79),(58,-42,74),(62,-34,70),(65,-25,66),(67,-17,63)],[(57,-42,90),(61,-35,86),(65,-28,83),(68,-20,79),(69,-13,76)]):
    p=sample(np.array(seed,float),np.linspace(0,4,19))
    p[:,0]+=2
    p[:,2]=1480-p[:,2]
    p[:,1]-=10.
    newX=[patch_obj.ray_cast((110,y,z),(-1,0,0))[1].x for _,y,z in p]
    curve=np.polyval(np.polyfit(p[:,1],newX,3),p[:,1])
    p[:,0]=.53*curve+.47*np.linspace(newX[0],newX[-1],len(newX))+2.44
    for offset,idx,r in ((-1.68,1,1.42),(0.,0,1.22)):
        q=p+np.array([offset,-.25*offset,0])
        pins.add(q,r*np.array([.02,.92]+[1.]*15+[.92,.02]),idx,12,(0,0,1))
pins.finish("月光 · 双金夹",[pinmat,pinmat2])
