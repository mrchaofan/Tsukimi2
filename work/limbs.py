"""Body, socks, shoes and hands. One scene unit equals one reference pixel."""
import bpy, bmesh
from math import sin, cos, pi, sqrt, atan2, copysign, exp
from mathutils import Vector
import bisect

def lin(v):
    v=v/255.
    return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
def material(label,hexcode,rough=.45,spec=.3,cloth=0):
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=tuple(lin(int(hexcode[i:i+2],16)) for i in (0,2,4))+(1.,)
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=rough
    p.inputs['Specular IOR Level'].default_value=spec
    if 'Sheen Weight' in p.inputs:p.inputs['Sheen Weight'].default_value=cloth
    return m

skin=material('素肌 / Porcelain','E4BFAE',.56,.26)
nail=material('指甲 / Blush','D6A59D',.35,.32)
knit=material('罗纹 / Ink','1D1C2B',.78,.14,.045)
knit_dark=material('针脚 / Indigo','171722',.76,.14,.03)
calf=material('牛皮 / Burnt umber','412525',.30,.39)
leather=material('鞍带 / Cordovan','48292A',.29,.4)
edge=material('皮边 / Antique wax','27181A',.38,.3)
stitch=material('蜡线 / Flax','906D5B',.6,.2)
rubber=material('橡胶 / Black','1A1719',.57,.26)
heel=material('鞋跟 / Stacked','241F20',.45,.31)
sign=1
def obj(name,v,f,m,sub=0):
    d=bpy.data.meshes.new(name)
    d.from_pydata([(sign*x,y,z) for x,y,z in v],[],f)
    d.update()
    bm=bmesh.new()
    bm.from_mesh(d)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(d);bm.free()
    o=bpy.data.objects.new(name+(' · L' if sign>0 else ' · R'),d)
    bpy.context.collection.objects.link(o)
    if m:d.materials.append(m)
    d.polygons.foreach_set("use_smooth",[True]*len(d.polygons))
    if sub:
        s=o.modifiers.new('圆润轮廓','SUBSURF')
        s.levels=s.render_levels=sub
    return o
def strip(rings,close=True,cap=True,cycle=False):
    n=len(rings[0])
    v=[p for ring in rings for p in ring]
    f=[]
    for j in range(len(rings)-1+int(cycle)):
        a=j*n
        b=((j+1)*n)%len(v)
        for i in range(n if close else n-1):
            k=(i+1)%n
            f.append((a+i,a+k,b+k,b+i))
    if cap and not cycle:
        f.extend([tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))])
    return v,f
def add(dest,partial):
    verts,faces=dest
    v,f=partial
    n=len(verts)
    verts.extend(v)
    faces.extend([tuple(i+n for i in p) for p in f])
def sroot(q,e=.8):return copysign(abs(q)**e,q)
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def angles(n):return [i*2*pi/n for i in range(n)]
def interpolate(rows,n=3):
    r=[]
    for i in range(len(rows)-1):
        a,b,c,d=[rows[min(len(rows)-1,max(0,i+k))] for k in (-1,0,1,2)]
        for t in seq(0,1,n)[:-1]:
            r.append([y*(1-3*t*t+2*t**3)+z*(3*t*t-2*t**3)+.5*(z-x)*t*(t-1)**2+.5*(w-y)*t*t*(t-1) for x,y,z,w in zip(a,b,c,d)])
    r.append(rows[-1])
    return r

def shank():
    # contours through the knee, under the skirt and into the sock band
    contours=[(360,63,-22,41,42),(380,63,-22,42,44),(393,63,-21,43.4,45.5),(407,63,-19,43.5,46),(422,62,-18,42.5,46),(443,60,-15,41,44.8),(455,59,-11,41.4,44.7),(468,57,-7,42.8,45.2),(480,56,-5,44.5,46.3),(495,55.5,-2,46.5,49),(514,55.7,.9,47,50),(535,57,2,48.4,51),(566,62,4,51.5,54.7),(598,66,6,56.5,61.4),(625,69,7,61.6,66.7),(655,72.5,9,66.7,71.9),(684,74,10,69.5,76),(703,73.6,10,70,77),(739,70,10,68,76),(783,67,12,65,75),(802,65,13,64.5,74)]
    rings=[]
    for z,cx,cy,rx,ry in contours:
        ring=[]
        for a in angles(48):
            u,v=cos(a),sin(a)
            medial=exp(-((z-522)/27)**2)*exp(-((u+.62)/.4)**2)*max(v,0)
            patella=exp(-((z-492)/20)**2)*max(v,0)**12
            tendons=exp(-((z-469)/29)**2)*max(-v,0)**3*cos(6*u)
            lateral=exp(-((z-480)/23)**2)*max(u,0)**5
            x=cx+rx*u-2.3*medial+.9*lateral
            y=cy+ry*v+2.2*medial+2.3*patella+2.2*tendons
            ring.append((x,y,z))
        rings.append(ring)
    obj('腿部 · Knee',*strip(rings),skin,2)

def stocking():
    rows=[(41,42,-3,25,44),(51,41,-2,27.6,50),(59,40,-3,29,50),(71,39,-5,29.7,49),(86,39,-9,30.2,44),(103,39,-14,30.4,39),(114,39,-15,30.2,36.7),(129,40,-15,28.5,35.5),(145,43,-16.5,27,33.6),(168,46,-18.5,26.4,32.7),(196,50,-19,28.8,33.5),(226,54,-21,32,36.3),(256,57,-22,36,38.8),(286,59,-23.2,41,42.6),(316,60.5,-24.7,45,46),(344,61.6,-24.7,47,48.3),(365,62,-23.5,47,49.2),(373,62.5,-23,46.5,49),(375,62.5,-23,46,48.4),(376.4,62.6,-23,45,47.5),(377.6,62.7,-23,45.8,47.8),(380,63,-22.6,46.5,48),(390,63,-21.5,46.3,48),(391.8,63,-21.5,45.9,47.6),(392.7,63,-21.5,44.9,46.4),(392.3,63,-21.5,43.3,45.2),(391.6,63,-21.5,42.4,44.4),(389,63,-21.5,41,43)]
    ribcount=32
    rings=[]
    for z,cx,cy,rx,ry in interpolate(rows,2):
        ring=[]
        for a in angles(5*ribcount):
            u,v=cos(a),sin(a)
            groove=.53*max(0,cos(ribcount*a))**3
            # Rib spacing and knit tension vary with the curvature of the calf
            extra=1.4*exp(-((z-109)/12)**2)*max(u,0)**6+1.2*exp(-((z-122)/11)**2)*max(-u,0)**6
            ring.append((cx+(rx-groove+extra)*u,cy+(ry-groove)*v,z+max(0,(z-344)/48)*(1.55*v-.8*u)))
        rings.append(ring)
    sock=obj('长袜 · 32 rib',*strip(rings),knit)
    sock.data.materials.append(knit_dark)
    for i,p in enumerate(sock.data.polygons):
        if i%5 in (0,4):p.material_index=1

def tube(path,r=.7,n=8,loop=False):
    rings=[]
    w=Vector((0,0,1))
    for i,p in enumerate(path):
        tangent=(Vector(path[(i+1)%len(path) if loop else min(i+1,len(path)-1)])-Vector(path[i-1 if loop or i else 0])).normalized()
        if abs(tangent.dot(w))>.99:w=Vector((0,1,0)) if abs(tangent.y)<.95 else Vector((1,0,0))
        u=tangent.cross(w).normalized()
        w=u.cross(tangent).normalized()
        rings.append([Vector(p)+r*(u*cos(a)+w*sin(a)) for a in angles(n)])
    return strip(rings,cycle=loop)
def interpolate_y(rows,y):
    i=max(0,min(len(rows)-2,bisect.bisect_right([r[0] for r in rows],y)-1))
    a,b=rows[i:i+2]
    t=max(0,min(1,(y-a[0])/(b[0]-a[0])))
    return [x+(z-x)*t for x,z in zip(a[1:],b[1:])]
def cx(y):return 38.8+.153*(y+35)
def shoe():
    # Y, half width, seam at outsole, crown height
    last=[(-65,.5,34,53),(-64,10,33.7,67),(-61.5,18,33.1,80),(-57,24.8,32.6,90),(-49,29,32,94),(-40,31.4,31,90),(-31,32,30,85),(-14,31,28,78),(-1,30.4,25.8,74),(13,31.8,21.5,73),(21,33.3,18.5,82),(29,34.6,16.3,95),(39,36.4,13.9,90),(49,38.1,11.9,80),(59,39.6,10.4,71),(72,41,10,61),(84,41.7,10.3,55),(98,41,11.3,51.8),(111,39.2,13.3,49.8),(121,35.9,15.8,49),(130,30.2,18.3,47.8),(137,22.2,20.8,44.5),(141,13,22.7,41),(143.6,4,24,36),(144,.75,24.2,32)]
    data=interpolate(last,3)
    def sample(y):return interpolate_y(data,y)
    # smooth heel and forefoot contours
    rings=[]
    for y,w,b,t in data:
        ring=[]
        for a in angles(40):
            h=.5+.5*sroot(sin(a),.69)
            x=w*sroot(cos(a),.75)
            narrowing=1-.21*max(0,(h-.55)/.45)**2*exp(-((y-29)/44)**2)
            ring.append((cx(y)+narrowing*x,y,b-1.35+(t-b+1.35)*h))
        rings.append(ring)
    obj('便鞋 · Upper',*strip(rings),calf,1)
    # full sole with bevelled welt
    def sole(zrange,name,m,chunk=data,extend=True):
        rings=[]
        for y,w,b,t in chunk:
            ring=[]
            for dw,z in zrange:
                da=dw[1] if isinstance(dw,tuple) else abs(dw)
                dx=dw[0] if isinstance(dw,tuple) else dw
                ny=(min(-.01,y+30)/36 if y<-30 else max(0,y-105)/39) if extend else 0
                wx=copysign(w,dx)+dx*sqrt(1-min(1,abs(ny))**3)
                yy=y+da*ny
                zz=z(b) if callable(z) else b+z
                ring.append((cx(yy)+wx,yy,zz))
            rings.append(ring)
        return obj(name,*strip(rings),m,1)
    sole([(a*d,z) for a,d,z in [(1,.05,.25),(1,2,.25),(1,2.7,-.3),(1,3,-1.6),(1,3.2,-8.5),(1,2.6,-9.9),(1,1.4,-10),(-1,1.4,-10),(-1,2.6,-9.9),(-1,3.2,-8.5),(-1,3,-1.6),(-1,2.7,-.3),(-1,2,.25),(-1,.05,.25)]],'鞋底 · Welt',rubber)
    # heel stack with clear step and two edge lines
    heelbase=[(-65,.2,34,0),(-64,9,33.5,0),(-62,16,33,0),(-57,23,32.5,0),(-49,28,32,0),(-38,30,31,0),(-23,30,29,0),(-9,30,27.3,0),(-6,29.5,26.8,0),(-5.5,28,26.5,0)]
    for name,m,ha,hb in [('叠跟 · Heel',heel,5.5,lambda b:b-8),('底片 · Lift',rubber,.1,6.1)]:
        z0=lambda b:ha
        z1=hb if callable(hb) else lambda b:hb
        side=[(.01,z0),(.63,z0),(1.25,lambda b:ha+.7),(1.35,lambda b:ha+1.6),(1.35,lambda b:z1(b)-1),(1.,z1),(.01,z1)]
        sole([((w,0),z) for w,z in side]+[((-w,0),z) for w,z in side[::-1]],name,m,interpolate(heelbase,2),False)
    # apron with high tongue
    apron=[(19,16,104),(20,20,105),(24,24,103),(30,26,99),(39,26.7,91.8),(51,27.4,81.5),(64,29,70.4),(78,31,62.1),(94,32.2,56.2),(109,30.7,53.6),(121,26.2,51),(130,20.3,49.6),(134,14.3,47.8),(136,6.4,45.8),(136.4,.6,45.6)]
    ap=interpolate(apron,4)
    def top(y,u,offset=0):
        w,z=interpolate_y(ap,y)
        zz=z-((w/29)**2)*10.8*(.64+.44*exp(-((y-38)/24)**2))*u*u
        yy=y+2*(u**2)*exp(-((y-18)/9)**2)
        return cx(y)+w*u,yy,zz+offset
    rings=[[top(y,u) for u in seq(-1,1,24)] for y,*_ in ap]
    apron_obj=obj('便鞋 · Apron',*strip(rings,False,False),leather)
    s=apron_obj.modifiers.new('皮厚','SOLIDIFY');s.thickness=2.8;s.offset=0
    l=[top(y,-1) for y,*_ in ap]
    r=[top(y,1) for y,*_ in ap]
    path=l+r[::-1]+[top(19,u) for u in seq(1,-1,15)[1:-1]]
    obj('滚边 · Moccasin',*tube(path,1.72,8,True),edge)
    def stitchup(paths):
        d=([],[])
        for path in paths:
            accum=0.
            for p,q in zip(path,path[1:]):
                a,b=Vector(p),Vector(q)
                length=(b-a).length
                if length<.1:continue
                while accum<length:
                    end=min(accum+1.78,length+.6)
                    add(d,tube([a+(b-a)*(accum/length),a+(b-a)*(end/length)],.29,5))
                    accum+=3.2
                accum-=length
        return d
    stitches=stitchup([[top(y,s,1.72) for y,*_ in ap[:-1]] for s in (-.965,.965)])
    obj('鞋面 · Saddle stitching',*stitches,stitch)
    # lower band from heel to buckle
    def amount(y,d):
        w,b,t=sample(y)
        return w*max(0,1-abs(d*2-1)**(2/.69))**(.75/2)*(1-.21*max(0,(d-.55)/.45)**2*exp(-((y-29)/44)**2))
    def collar(y,s,k):
        w,b,t=sample(y)
        h=min(t-2,87-(y+51)*.388)
        h-=k*8.2
        if y<-55:
            q=max(0,(y+56.8)/1.8)
            h=88.5-8.2*k-1.5*q

            yy=y-(1-q)*k*3.5
            return cx(yy)+s*(.14+(12.5+3*k)*sqrt(q)),yy,h
        return cx(y)+s*(amount(y,(h-b+1.35)/(t-b+1.35))+.82),y,h
    for sgn in (-1,1):
        yy=seq(-56.8,-55.1,8)+seq(-55,51,55)
        rings=[[collar(y,sgn,k) for k in seq(0,1,4)] for y in yy]
        o=obj('便鞋 · Collar',*strip(rings,False,False),leather)
        sol=o.modifiers.new('皮厚','SOLIDIFY');sol.thickness=1.5;sol.offset=0
        obj('沿条 · Piping',*tube([collar(y,sgn,1.) for y in yy],.69),edge)
        obj('缝线 · Binding',*stitchup([[collar(y,sgn*1.025,.82) for y in yy]]),stitch)
    # arched leather strap follows the top of the shoe from side to side
    def strap(u,t):
        y=43+t*19-10*abs(u)**3
        w,b,z=sample(y)
        _,h=interpolate_y(ap,y)
        x=w*sroot(sin(u*pi/2),.9)*1.055
        v=abs(u)
        zz=h+3.1-((h+3.1)-(47-t*5))*(.26*v**2+.74*v**3.3)
        return cx(y)+x,y,zz
    rings=[[strap(u,t) for u in seq(-1,1,48)] for t in seq(0,1,10)]
    o=obj('鞍带 · Strap',*strip(rings,False,False),leather)
    so=o.modifiers.new('带厚','SOLIDIFY');so.thickness=2.95;so.offset=0
    ob=o.modifiers.new('边缘','BEVEL');ob.width=.7;ob.segments=3
    paths=[[strap(u,t) for u in seq(-1,1,48)] for t in (0,1)]
    for p in paths:obj('鞍带 · Edge',*tube(p,1.1),edge)
    for sgn in (-1,1):
        obj('鞍带 · Edge',*tube([strap(sgn,t) for t in seq(0,1,10)],1.1),edge)
    # Penny slot
    path=[]
    for a in angles(32):
        x,y,z=strap(.265*sroot(cos(a),.5),.5+.103*sroot(sin(a),.5))
        path.append((x,y,z+1.9))
    o=obj('钱币槽 · Keeper',path,[tuple(range(len(path)))],edge)
    obj('钱币槽 · Lip',*tube(path,.54,6,True),calf)
    # rear vertical seam
    path=[(cx(y),y,z) for y,z in [(-62,33),(-64,38),(-65.1,49),(-65.4,55),(-64.7,63),(-63.3,72),(-60.5,83),(-57,90),(-51,93)]]
    obj('后跟 · Centre seam',*tube(interpolate(path,3),.92),edge)

def hand():
    # Local X points away from the thigh. Fingers are independently curved in three dimensions.
    parts=([],[])
    wrist=[
        (797,172.6,18,17.8,21),(782,173.5,20,17.2,20.7),
        (771,174.4,21.4,17.1,20.9),(762,176,21.8,16.4,21.9),
        (756,177.5,22,16.2,23.6),(749,179,22.5,16.2,26.2),
        (739,181,23.4,15.6,28.7),(730,182.5,23.7,15.6,29.5),
        (720,184.6,23.2,15.4,29.2),(715,185.6,22.8,14,28.7),
        (710,186,22.8,12,27.5),(706,186,22.8,9.7,26.5),
        (704,186,22.8,7.1,23.8),(703,186,22.8,3,19.5)]
    rings=[]
    for z,cx,cy,rx,ry in interpolate(wrist,3):
        ring=[]
        for a in angles(40):
            u,v=sroot(cos(a),.85),sroot(sin(a),.83)
            x,y=cx+rx*u,cy+ry*v
            x+=max(u,0)*exp(-((z-729)/20)**2)*.68*cos((y-1)*2*pi/14)
            x+=max(-u,0)**2*1.85*exp(-((z-725)/14)**2)
            ring.append((x,y,z))
        rings.append(ring)
    add(parts,strip(rings))
    nails=([],[])
    def finger(rows,thumb=False):
        rings=[]
        if not thumb:
            dy= (-3.0 if rows[0][1]<5 else -.85 if rows[0][1]<20 else .65 if rows[0][1]<35 else 1.95)
            rows=[(x,y+dy*max(0,min(1,(720-z)/23)),z,rx,ry) for x,y,z,rx,ry in rows]
        path=interpolate(rows,3)
        for i,(x,y,z,rx,ry) in enumerate(path):
            tangent=(Vector(path[min(i+1,len(path)-1)][:3])-Vector(path[max(0,i-1)][:3])).normalized()
            lateral=Vector((.03,1,0)) if not thumb else Vector((-.94,.35,0))
            u=tangent.cross(lateral).normalized()
            v=u.cross(tangent).normalized()
            ring=[Vector((x,y,z))+u*rx*sroot(cos(a),.89)+v*ry*sroot(sin(a),.94) for a in angles(20)]
            rings.append(ring)
        add(parts,strip(rings))
        # nail beds with curved sidewalls
        tip=Vector(path[-1][:3]);root=Vector(rows[-4][:3])
        axis=(tip-root).normalized()
        out=axis.cross(lateral).normalized()
        along=out.cross(axis).normalized()
        r=rows[-4][-2]
        h=4.0 if thumb else .81*r
        w=3.55 if thumb else .63*r
        origin=tip-axis*(h+2.35)+out*(r+.08)
        loops=[]
        for thick,sc in [(-2.,.88),(-.56,1.),(.04,1.),(.31,.89),(.36,.6),(.37,.24)]:
            loop=[]
            for a in angles(16):
                u=sc*sroot(cos(a),.72);v=sc*sroot(sin(a),.72)
                point=origin+axis*h*u+along*w*v+out*(thick-.9*v*v-.9*u*u-.65*u)
                loop.append(point)
            loops.append(loop)
        add(nails,strip(loops))
    # Pulses in each profile mark the MCP, PIP and DIP joints
    finger([(181,6,726,9,5),(186,3.4,718,11.5,8.3),(189,2,710,9,7.1),(189,1,704,6.5,5.75),(188.7,.3,697,6,5.1),(188,.1,690.8,6.1,5.6),(187,-.3,687,5.6,5.2),(184.8,0,681.5,5.1,4.8),(182,.6,677,5.2,4.8),(178.4,1.3,673.2,4.8,4.4),(174.8,2.1,670.1,4.35,4),(172.1,2.7,668.5,3.4,3.4),(170.7,3.1,667.7,2.1,2.3),(170,3.3,667.3,.55,.6)])
    finger([(183,14,728,12,8.5),(187,14.6,719,13.8,9.2),(189.6,14.5,711,10.8,8.5),(190,14.7,704,7.7,6.6),(189,14,694,6.6,5.8),(187.8,13.4,686,6.8,6.05),(186.5,13,681.5,6.7,6.2),(184.4,12.7,676.8,6.2,5.8),(179.5,12.7,670.1,5.6,5.25),(176,12.7,666.2,5.6,5.35),(171,12.6,662.3,5.1,5.1),(166.5,12.65,659.1,4.92,4.85),(163.7,12.7,657,3.9,4.2),(161.9,12.7,655.8,2.2,2.5),(161,12.7,655.4,.6,.65)])
    finger([(183,28.5,728,13.5,8.9),(187.5,28,718.9,14.3,9.2),(189.5,28.4,710,10.9,8.4),(189,28.9,703,8.2,7.25),(187.1,28.7,693.8,7,6.4),(185.7,28,685,7.25,6.75),(184.7,27.4,680,7,6.35),(182.2,27,675,6.4,6.1),(177.1,26.5,667.2,6,5.4),(173.8,26.1,663.6,6,5.4),(169,25.6,659.3,5.7,5.3),(164,25.1,655.8,5.25,5.1),(161.4,24.9,654.2,4.35,4.5),(159.5,24.7,653.15,2.6,2.75),(158.6,24.5,652.6,.7,.7)])
    finger([(183,42,729,10.9,8.6),(185.8,42,720.5,12.3,8.5),(187.1,42.4,712.6,10.4,8),(187.3,42.6,705.4,7.7,6.6),(186.5,42.8,697,6.65,6.3),(185.4,42.7,688,7.15,6.45),(184.4,42.2,683.2,6.65,6.1),(182.2,41.6,678.3,6.1,5.85),(178,40.9,672.2,5.85,5.55),(175.4,40.5,669,5.8,5.5),(171.1,39.7,665.7,5.45,5.2),(166.6,39.4,662.4,5,4.95),(164,39.2,660.2,4.15,4.2),(162.3,39,659,2.2,2.6),(161.4,39,658.4,.7,.7)])
    finger([(176,31.7,753,8.5,9.7),(174,36,744,12,12),(173,39.8,736,12.7,11.7),(172,43.3,729,11.4,10.6),(170.5,47.2,719,9.6,8.9),(170,51.2,711,8.3,7.9),(169.4,52.1,706,7.5,7.9),(168.7,51.9,701,6.6,7),(167.5,51.1,695,6.3,6.45),(166.7,49.7,689,6.25,6.15),(166.5,48.6,685,5.7,5.9),(166.8,47.3,682,4.7,5.1),(167.3,46.5,680.6,2.9,3.35),(167.6,46.2,679.9,.5,.7)],True)
    hand=obj('手 · Relaxed',*parts,skin)
    hand.data.remesh_voxel_size=.74
    hand.data.remesh_voxel_adaptivity=0.
    hand.data.use_remesh_preserve_volume=True
    def apply(o,mod):
        with bpy.context.temp_override(object=o,active_object=o,selected_objects=[o],selected_editable_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    with bpy.context.temp_override(object=hand,active_object=hand,selected_objects=[hand],selected_editable_objects=[hand]):
        bpy.ops.object.voxel_remesh()
    if len(hand.data.materials)<1:hand.data.materials.append(skin)
    sm=hand.modifiers.new('Relax','SMOOTH');sm.iterations=10;sm.factor=.53
    apply(hand,sm)
    if len(hand.data.polygons)>24000:
        dec=hand.modifiers.new('Reduce','DECIMATE');dec.ratio=.57
        apply(hand,dec)
    hand.data.polygons.foreach_set('use_smooth',[True]*len(hand.data.polygons))
    print('HAND EULER',len(hand.data.vertices)-len(hand.data.edges)+len(hand.data.polygons))
    beds=obj('甲床 · Nails',*nails,nail,1)
    for o in (hand,beds):
        other=o.copy()
        other.data=o.data.copy()
        other.name=o.name[:-1]+'R'
        bpy.context.collection.objects.link(other)
        for v in other.data.vertices:v.co.x*=-1
        other.data.flip_normals()

for sign in (1,-1):
    shank()
    stocking()
    shoe()
    if sign==1: hand()
