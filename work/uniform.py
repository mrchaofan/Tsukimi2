"""Tailored sailor blouse, double soutache collar and knife pleats.  Coordinates from the two orthographic views."""
import bpy, bmesh
from mathutils import Vector
from math import pi, sin, cos, sqrt, exp, radians
TAU=2*pi
def mat(name,hexcode,rough=.69,sheen=.12,metal=0,grain=0.075):
    c=tuple(((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
    m=bpy.data.materials.new(name)
    m.diffuse_color=c;m.use_nodes=True
    t=m.node_tree;p=t.nodes.get('Principled BSDF')
    for k,v in [('Base Color',c),('Roughness',rough),('Metallic',metal),('Sheen Weight',sheen),('Specular IOR Level',.26)]:
        p.inputs[k].default_value=v
    if grain:
        tex=t.nodes.new('ShaderNodeTexNoise');tex.location=(-640,-160);tex.inputs['Scale'].default_value=1.85
        tex.inputs["Detail"].default_value=1.5
        pos=t.nodes.new('ShaderNodeTexCoord');pos.location=(-850,-120)
        bump=t.nodes.new('ShaderNodeBump');bump.location=(-355,-200)
        bump.inputs['Strength'].default_value=grain;bump.inputs['Distance'].default_value=.12
        t.links.new(pos.outputs['Object'],tex.inputs['Vector']);t.links.new(tex.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m
base=mat('制服  ·  Midnight serge','27283A',.71,.072)
skirt=mat('制服  ·  Pleated twill','252639',.74,.083)
trim=mat('制服  ·  Ivory braid','EEE2CD',.57,.19)
braid=mat('制服  ·  Bound edges','292A40',.63,.128)
gold=mat('制服  ·  Lunar embroidery','E3B665',.34,.22,.47,.12)
goldedge=mat('制服  ·  Bullion thread','FFE6A8',.28,.21,.55,.05)
tie=mat('领结  ·  Garnet silk','902B35',.5,.19,.0,.043)
tieedge=mat('领结  ·  Rolled edge','93313B',.47,.15,.0,.035)
liner=mat('制服  ·  Lining','161521',.78,.025,0,0)
def pos(q): return (q[0],q[1],1480.-q[2])
def mesh(name,verts,faces,materials,ms=None,th=0.,bev=0.,weld=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata([pos(v) for v in verts],[],faces);data.update()
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
    for m in materials:data.materials.append(m)
    if ms is not None:data.polygons.foreach_set('material_index',ms)
    bm=bmesh.new();bm.from_mesh(data)
    if weld:bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.01)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(data);bm.free()
    data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    if th:
        md=obj.modifiers.new('Double cloth','SOLIDIFY');md.thickness=th;md.offset=0
    if bev:
        md=obj.modifiers.new('Bound edge','BEVEL');md.width=bev;md.segments=3;md.angle_limit=.64
    return obj
def tube(name,rows,mats,ids=None,cap=True,th=0.,bev=0.):
    n=len(rows[0]);verts=sum(rows,[]);faces=[];ms=[]
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n
            faces.append((a,a+n,b+n,b));ms.append(ids[i] if ids else 0)
    if cap:
        faces += [tuple(range(n)),tuple(range(len(verts)-1,len(verts)-n-1,-1))];ms.extend([0,0])
    return mesh(name,verts,faces,mats,ms,th,bev)
def line(name,curves,material,rad,cyc=False):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.resolution_u=1;data.bevel_depth=rad;data.bevel_resolution=1;data.materials.append(material)
    for curve in curves:
        spl=data.splines.new('POLY');spl.points.add(len(curve)-1)
        spl.points.foreach_set('co',[e for pt in curve for e in (*pos(pt),1)])
        spl.use_cyclic_u=cyc
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj)
def cat(points,k=4):
    out=[]
    for i in range(len(points)-1):
        p0,p1,p2,p3=[points[max(0,min(i+d,len(points)-1))] for d in (-1,0,1,2)]
        for j in range(k):
            t=j/k
            out.append(tuple(.5*(2*b+t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d)))) for a,b,c,d in zip(p0,p1,p2,p3)))
    return out+[points[-1]]
def g(x):return exp(-x*x)
def mix(a,b,f):return (1-f)*a+f*b
def ang(n):return [TAU*i/n for i in range(n)]
# Blouse
def backline(a,v,rx,cy,ry):
    s=sin(a);c=cos(a)
    r=abs(s);q=abs(c)
    # easing across bust and shoulder blades
    bu=(4.4*g((r-.43)/.33)-2.4*g(r/.22))*g((v-382)/49) if c<0 else 1.4*g((v-330)/63)*g((r-.54)/.32)
    w=v - 499 - 20*sin(3*a+.2) + 9*sin(6*a)
    dr=(3.3*g(w/13)-2.25*g((w+15)/8))*g((v-503)/44)
    w=v-535-3*sin(4*a+.9)-7*sin(2*a-.6)
    dr+=2.15*g(w/9)-1.65*g((w+10)/5)
    dr+=g((r-.84)/.23)*(3.0*sin(r*13+v*.035+2*s)+1.5*sin(32*r+v*.057+s))*g((v-448)/97)
    dr+=1.07*cos(14*a+.025*v)*g((v-411)/130)
    dr+=1.65*g((v-477-30*s+8*c)/21)*sin(4*a-1.7)
    dr+=2.05*g((v-434-44*r)/47)*sin(13*a+.023*v+.3)
    dr+=1.3*g((v-378)/64)*sin(20*a-.03*v)*g((r-.85)/.28)
    vv=v+(1.8*sin(a*3+.55)+1.25*cos(2*a))*g((v-544)/48)
    return ((rx+dr)*s,cy-(ry+dr+bu)*c,vv)
shape=[(223,34,-6,36),(228,47,-5,44),(236,64,-4,47),(245,91,-2,50),(255,120,0,52),(267,139,2,56),(284,142,4,62),(317,141,10,76),(346,136,18,86),(377,127,25,94),(404,120,26,96),(438,112,23,91),(469,105,23,85),(490,102,24,82),(509,105,23,84),(529,108,23,86),(547,110,24,85),(553,109,24,84),(556,106,24,81),(557,101,24,76)]
blouse=[[backline(a,*p) for a in ang(104)] for p in cat(shape,4)]
tube('上衣  /  Sailor blouse',blouse,[base])
line('上衣  /  Hem selvage',[blouse[-11]],braid,.32,True)
# long gathered bishop sleeves
sleeve=[(266,131,1,8,12),(270,137,1,15,22),(281,142,2,20,31),(302,144,4,25,38),(325,145,5,28,42),(351,146,7,29,43),(395,145,8,31,41),(435,147,10,34,40),(471,150,11,38,41),(498,153,12,39,42),(531,157,14,42,43),(566,161,14,44,45),(593,167,15,45,46),(615,171,15,45,47),(638,172,15,42,45),(657,172,16,35,40),(668,172,17,28,31),(674,172,18,23,25),(678,172,18,20,22)]
def sleevepoint(d,a,v,xc,yc,rx,ry):
    s=sin(a);c=cos(a)
    b=(v-663)/39
    theta=a+.12*sin(5*a+.75)+.007*(v-660)
    dr=(1.6*sin(10*theta+.32)+1.25*cos(13*a+b)+.78*sin(18*a-b))*g(b)
    dr+=g((v-576)/65)*(2.0*sin(4*a+.023*v)+1.25*cos(7*a-.028*v+.75))
    w=v-503-21*s+10*c
    dr+=g((s+.8)/.49)*(2.3*g(w/11)-1.75*g((w-13)/7)+1.4*g((w+20)/12))
    dr+=g((v-412)/110)*(1.7*sin(5*a-.011*v+.5)+.8*sin(9*a+.013*v))
    dr+=g((v-315)/45)*(1.6*sin(8*a+.5)+.85*cos(12*a+.028*v))
    compression=7.5*g((v-620)/50)*max(-s,0)**2.2
    dr+=2.5*sin(a*5+v*.045+1.1)*g((v-442)/97)*g((s+.32)/.45)
    dr+=3.1*g((v-490+34*s+10*c)/14)*g((s+.73)/.45)
    dr-=1.7*g((v-471+34*s+10*c)/11)*g((s+.73)/.45)
    dr+=.6*g((v-670)/29)*sin(15*a-.02*v)
    return (d*(xc+(rx+dr)*s+compression),yc-(ry+dr)*c,v-2*s*g((v-677)/33))
for d,mk in [(1,'A'),(-1,'B')]:
    sr=[[sleevepoint(d,a,*p) for a in ang(72)] for p in cat(sleeve)]
    tube('泡袖  /  Gathered sleeve '+mk,sr,[base])
    line('袖缝  /  Sleeve '+mk,[[r[43] for r in sr[16:-3]]],braid,.34)
    def cuff(a,v,eps=0):
        t=(v-673)/37;s=sin(a);c=cos(a)
        return (d*(172+2.5*t+(23.55+t+eps)*s),18+3.5*t-(25+t+eps)*c,v-2.5*s-c)
    cpts=[(672,.0),(673,.4),(675,0),(683,0),(683.4,.22),(688,.22),(688.4,0),(693.2,0),(693.6,.22),(698.2,.22),(698.6,0),(707,0),(709,.32),(710,0)]
    cr=[[cuff(a,*p) for a in ang(64)] for p in cpts]
    tube('袖口  /  Striped cuff '+mk,cr,[base,trim],[1 if i in [4,8] else 0 for i in range(len(cr)-1)],False,1.75,.49)
    line('袖口  /  Edge '+mk,[cr[i] for i in (1,-2)],braid,.43,True)
# skirt and inner lining
# returning edges run underneath each exposed pleat
profile=[(-.37,.405),(-.30,.195),(-.23,.107),(-.12,.058),(.08,.026),(.29,.008),(.476,.0),(.526,.014),(.55,.05),(.556,.127),(.52,.23),(.36,.46),(.26,.693),(.24,.82),(.25,.94),(.293,.996),(.35,1.0),(.43,.936),(.514,.766),(.59,.585)]
pleatshape=[(541,99,22,77,3.6),(549,103,22,80,3.7),(568,114,21,86,3.9),(602,127,19,95,5.7),(648,141,15,106,8.1),(694,152,13,115,10.7),(738,158,11,122,12.0),(781,162,10,127,12.7),(807,165,10,129,13.3),(813,165.65,10,129.7,13.4)]
def pleatrow(v,rx,cy,ry,depth):
    t=(v-541)/272;points=[]
    N=20
    for i in range(N):
        for f,k in profile:
            a=TAU*(i+f+.225)/N
            a+=t*.005*sin(3*a+.37)
            s=sin(a);c=cos(a)
            r= -depth*k-8.1*g((v-697)/72)*g(c/.34) + (.75*sin(7*a+.3)+.55*cos(4*a))*t**2
            vv=v+t*t*(1.4*cos(4*a)+1.25*cos(2*a)+1.05*sin(5*a+.46)-2*k)
            points.append(((rx+r)*s,cy-(ry+r)*c,vv))
    return points
pr=[pleatrow(*p) for p in cat(pleatshape,3)]
tube('百褶裙  /  Twenty knife pleats',pr,[skirt],None,False,.28,.12)
line('裙摆  /  Turned edge',[pr[-1]],braid,.34,True)
inner=[[(sin(a)*(rx-depth-2-8.5*g((v-697)/72)*g(cos(a)/.34)),cy-cos(a)*(ry-depth-2),v) for a in ang(64)] for v,rx,cy,ry,depth in cat(pleatshape[:6],3)]
tube('内衬  /  Lining',inner,[liner])
# Sailor flap. Each row is inner neckline, outer edge, and shoulder crown offsets.
# First rows at the broad hem are indexed independently to preserve mitred braid.
hem=[]
for dh in [0,2,7,7.35,12.05,12.4,18,18.35,23.05,23.4]:
    hem.append((0,-100+dh*.18,375-dh,123+dh*.175,-57+dh*.056,374-dh,0,0))
collarshape=hem[-1:]+[
(0,-92,332,131,-52,331,-1,-.2),
(0,-87,305,136,-47,305,-1,-.6),
(0,-81,280,140,-41,284,-2,-1),
(0,-73,256,142,-32,271,-3,-4),
(0,-62,233,143,-24,265,-3,-6),
(0,-50,216,143,-15,262,-3,-13.5),
(14,-44,217,143,-6,261,-2,-12),
(29,-35,218,143,3,261,-2,-10),
(39,-24,222,142,13,263,-2,-9),
(44,-12,225,141,23,266,-3,-8),
(45,0,229,139,34,271,-3,-7),
(41,16,236,134,46,278,-2,-5),
(36,30,245,126,57,287,2,-4),
(32,43,255,115,68,297,4,-3),
(27,55,268,102,79,308,4,-2),
(22,68,282,88,87,318,5,-1),
(17,81,297,72,96,329,4,0),
(12,94,312,55,104,340,3,0),
(7,103,325,37,113,350,2,0),
(2,113,338,22,120,360,1,0),
(1.55,118,344,15,124,365,0,0)]
rows=hem[:-1]+cat(collarshape,4)
bounds=[0,2,7,7.35,12.05,12.4,18,18.35,23.05,23.4,25]
n=24
def uvcols(r):
    p=Vector(r[:3]);q=Vector(r[3:6])
    length=(q-p).length
    width=(q-p+Vector((0,(q.y-p.y)*.86-4*r[6],-4*r[7]))).length
    width=max(.86*length,min(width,length*1.27))
    s=min(1,width/28)
    b=[(bd*s/width) for bd in bounds]
    return b + [mix(b[-1],1.,(i+1)/n) for i in range(n)]
def coat(r,u,d,delta):
    x0,y0,v0,x1,y1,v1,ay,av=r
    l=1-u;k=4*u*l
    y=mix(y0,y1,l*(.14+.86*l))+ay*k
    x=d*mix(max(0,x0),x1,l)
    v=mix(v0,v1,l)+av*k
    if v<271 and y<-35:
        v-=3.0*g((x-31*d)/24)*g((v-220)/14)
    if y<0:
        y-=delta*(1. if v>270 else .5)
        v-=delta*.4
    else:
        y+=delta*.7;v-=delta*.7
    return (x,y,v)
cp=[];cf=[];cms=[];lines=[];edges=[]
for d in [1,-1]:
    cr=[]
    for i,r in enumerate(rows):
        row=[]
        for j,u in enumerate(uvcols(r)):
            emb=0. if i in (0,1,2) or j in (0,1,2) else (0. if i in (3,4,7,8) or j in (3,4,7,8) else 0)
            row.append(coat(r,u,d,emb))
        cr.append(row)
    L=len(cr[0]);off=len(cp);cp+=sum(cr,[])
    for i in range(len(cr)-1):
        for j in range(L-1):
            a=off+i*L+j
            cf.append([a,a+L,a+L+1,a+1])
            cms.append(1 if min(i,j) in (3,7) else 0)
    edges.extend([[r[0] for r in cr], cr[0],[r[-1] for r in cr[len(hem)+4*5:]]])
mesh('水手领  /  Mitred double braid',cp,cf,[base,trim],cms,1.3,.19,True)
line('衣领  /  Piping',edges,braid,.9)
# Crescent, made of two intersecting circular outlines
def moon(x,v):
    return (4+x,-101.62+(375-v)*.18+.00225*(x+4)**2+.032*abs(x+4),v)
moonpts=[]
r=11.;ri=9.35;dx=4;dy=-4.5
from math import atan2,acos
alpha=atan2(dy,dx);dd=sqrt(dx*dx+dy*dy)
a=acos((r*r+dd*dd-ri*ri)/(2*r*dd))
b=acos((r*r-dd*dd-ri*ri)/(2*ri*dd))
for i in range(49):
    t=i/48;u=alpha+a+t*(TAU-2*a);w=alpha+b+t*(TAU-2*b)
    moonpts.append([moon(r*cos(u),332+r*sin(u)),moon(dx+ri*cos(w),332+dy+ri*sin(w))])
mesh('金月  /  Crescent emblem',sum(moonpts,[]),[(i*2,i*2+1,i*2+3,i*2+2) for i in range(48)],[gold],th=.85,bev=.2,weld=True)
line('金月  /  Goldwork',[ [p[j] for p in moonpts] for j in (0,1)],goldedge,.30)
# Neckerchief from collar to square knot
def silk(d,pts,tip=False):
    body=[]
    for x,y,v,w,h,theta in cat(pts,5):
        row=[]
        for a in ang(40):
            phi=radians(theta)
            s=sin(a);c=cos(a)
            yy=h*c*(.88+.23*cos(2*pi*s+v*.019+d*.64))
            xx=w*s
            row.append((d*(x+xx*cos(phi)+yy*sin(phi)),y-xx*sin(phi)+yy*cos(phi),v+(xx*.47 if not tip else xx*.07)))
        body.append(row)
    code='R' if d>0 else 'L'
    tube(('领巾  /  Scarf ' if not tip else '飘带  /  Tail ')+code,body,[tie])
    line('丝边  /  Rolled edge '+code,[[r[j] for r in body] for j in (10,30)],tieedge,.43)
for d in [1,-1]:
    wing=[]
    for x,y,v,h,r in cat([(105,73,309,1,1),(96,77,315,4,3),(83,85,322,9,5),(71,92,329,12,6),(56,99,338,12.5,6),(42,105,346,11.5,6),(28,111,354,9.5,6),(18,116,357,8.5,5),(10,120,358,7,4)],5):
        wing.append([(d*x,y+r*cos(a)+.49*h*sin(a),v+.58*h+h*sin(a)) for a in ang(32)])
    tube('领巾  /  Scarf '+('R' if d>0 else 'L'),wing,[tie])
    line('领巾  /  Scarf border',[[r[8] for r in wing]],tieedge,.44)
    silk(d,[(7.5,126,363,7,5,8),(10.5,130,373,10,7,17),(16.2,137,393,14,8,20),(22,142-3*d,414,17,10,26),(27,144-4*d,431,18,10,31),(30,146-4*d,449,16,9,30),(32,146-5*d,471,10,6,27),(34,144-5*d,493+(4 if d==1 else -6),2.0,1.6,24),(34,144-5*d,496+(4 if d==1 else -6),.3,.3,22)],True)
knot=[]
for v,w,ry in cat([(346,13,7),(347,17,9),(350,20,11),(355,19,12),(363,18,12),(369,17,11),(372,15,9),(373,12,8)],4):
    row=[]
    for a in ang(56):
        s=sin(a);c=cos(a)
        fr=1.2*cos(a*4+(v-346)*.08)
        row.append((s*(w+fr),123.6+(v-355)*.47-(ry+fr)*c,v-2.9*s+1.15*c))
    knot.append(row)
tube('领结  /  Silk knot',knot,[tie])
line('结边  /  Silk binding',[knot[6],knot[-6]],tieedge,.61,True)
