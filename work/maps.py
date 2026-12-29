from analyze import *
from PIL import Image,ImageDraw,ImageFont
ims=Image.new('RGB',(1600,1120),'#1b2329')
d=ImageDraw.Draw(ims);font=ImageFont.truetype('/System/Library/Fonts/Monaco.ttf',11)
def draw(u,v,w,h,x0,y0,sc,mask,P,Q):
 def uv(i):return (u+(P[i]-x0)*sc,v+(y0-Q[i])*sc)
 pts=[j for j in np.where(mask)[0] if u<=uv(j)[0]<u+w and v<=uv(j)[1]<v+h]
 for a,b in e.keys():
  if a in pts and b in pts:d.line([uv(a),uv(b)],fill='#56657c')
 for a in pts:
  X,Y=uv(a);d.ellipse((X-2,Y-2,X+2,Y+2),'#5bdbae')
  d.text((X,Y-8),str(a),font=font,fill='#eef3f5',anchor='mm')
x,y,z=verts.T
draw(0,0,895,595,-4,338,13,y<-95,x,z)
draw(0,595,730,500,-3,287,16,y<-118,x,z)
draw(935,0,660,1120,-171,440,4.3,x>=-1,y,z)
ims.save('/tmp/ts_mesh.png')
