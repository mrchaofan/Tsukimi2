from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
import numpy as np, json
def font(n,bold=False):
 return ImageFont.truetype('/System/Library/Fonts/STHeiti '+('Medium' if bold else 'Light')+'.ttc',n)
def load(p):return Image.open(p).convert('RGB')
def fit(im,w,h):
 return im.resize((w,h),Image.Resampling.LANCZOS)
def blend(ims,delta=66):
 out=np.array(ims[0]).astype(float)
 for ob in ims[1:]:
  b=np.array(ob).astype(float);t=np.linspace(0,1,delta)[None,:,None];t=t*t*(3-2*t)
  x=out[:,-delta:,:]*(1-t)+t*b[:,:delta,:]
  out=np.concatenate([out[:,:-delta,:],x,b[:,delta:,:]],axis=1)
 return Image.fromarray(out.round().astype('uint8'))
views=[load('work/view_'+j+'.png') for j in 'ABC']
clean=blend(views,90)
clean.save('三视图.png')
blend(views[:2],55).save('work/preview.png')
design=load('work/guide.png')
# Comparison of the fixed scale and horizontal centers, isolating the two plates.
paper='#F5F4F2';ink='#242332';muted='#686677';accent='#937046'
board=Image.new('RGB',(2056,1892),paper)
dr=ImageDraw.Draw(board)
def label(x,y,s,size=27,color=ink,bold=False):
 dr.text((x,y),s,font=font(size,bold),anchor='lt',fill=color)
label(50,38,'月见   /   反身造型对照',42,ink,True)
label(1667,50,'TSUKIMI     •     01',24,accent)
dr.line((50,115,2006,115),fill='#bdb9b6',width=2)
for i,(txt,col) in enumerate([('原图',ink),('灰模',ink),('材质',ink)]*2):
 x=50+(i//3)*998+(i%3)*323;w=314
 label(x,153,('正面' if i<3 else '侧面')+'    /    '+txt,25,col)
 h=1020
 if i%3==0:
  mid=330 if i<3 else 980
  im=fit(design.crop((mid-231,0,mid+231,1500)),w,h)
 else:
  a='A' if i<3 else 'B'
  im=load(('work/clay_' if i%3==1 else 'work/view_')+a+'.png')
  hh=im.height;ww=im.width
  # the studio cameras look down 2.86 degrees
  scale=hh/1.773*1.62/1471
  mid=ww/2-(0 if i<3 else .006*hh/1.773)
  sole=hh/2+.812*hh/1.773
  im=fit(im.crop((round(mid-231*scale),round(sole-1480*scale),round(mid+231*scale),round(sole+20*scale))),w,h)
 board.paste(im,(x,205))
label(50,1263,'面部   /   正面与斜侧',28,ink,True)
faces=[design.crop((219,0,444,225)),load('work/clay_F.png'),load('work/face_final.png'),load('work/oblique.png'),load('work/clay_E.png'),load('肖像.png')]
for i,im in enumerate(faces):
 x=50+(i//3)*998+(i%3)*323
 if i in [4,5]:
  ss=im.height; im=im.crop((im.width*.5-ss*.325,ss*.026,im.width*.5+ss*.325,ss*.676))
 if i==3:im=ImageOps.fit(im,(1050,1050),centering=(.5,.1))
 board.paste(ImageOps.fit(im,(314,314),Image.Resampling.LANCZOS),(x,1325))
 label(x,1662,['原图','灰模','材质','补充参考','灰模','材质'][i],22,muted)
dr.line((50,1720,2006,1720),fill='#bdb9b6',width=2)
label(50,1763,'头部面向月牙，胸前领巾与鞋尖朝另一侧。',28,ink)
label(50,1820,'全身按统一比例排列。影棚相机略微俯拍，斜侧补图只用于辅助观察。',23,muted)
board.save('对比图.png')
im=load('work/landmarks.png')
board=Image.new('RGB',(im.width+96,im.height+255),paper);dr=ImageDraw.Draw(board)
label(48,31,'头部拟合   /   正面与侧面',36,ink,True)
label(48,93,'红点为造型控制点，青线为基础网格投影。遮挡区和内部控制点一并显示。',23,muted)
board.paste(im,(48,151));label(48,im.height+186,'工作底图按 1500 px 高度归一化，头部侧视纵坐标加 9 px。',22,muted)
board.save('work/锚点图.png')
for p in ['三视图.png','对比图.png','肖像.png','work/锚点图.png','work/preview.png']:
 im=Image.open(p);im.verify()
 print(p,im.size)
