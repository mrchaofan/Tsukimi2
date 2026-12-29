from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
rng=np.random.default_rng(71)
def sat(x):return np.clip(x,0,1)
def gauss(x):return np.exp(-x*x)
def mix(c,b,w):return c+(np.asarray(b)-c)*np.asarray(w)[...,None]
def save(tex,file):Image.fromarray(np.round(np.clip(tex,0,255)).astype('uint8')).save('work/'+file+'.png')
v,u=np.mgrid[0:1280,0:1024].astype('f')
x=u/5-102.4;v=v/5+10
a=np.abs(x);c=np.zeros((*v.shape,3),'f')+[230,192,176]
c=mix(c,[242,159,156],.30*gauss((v-145)/14)*gauss((a-36)/17))
c=mix(c,[218,139,136],.37*gauss((v-155)/7)*gauss(x/11))
c=mix(c,[172,108,99],.44*gauss((v-120)/11)*gauss((a-29)/17))
c=mix(c,[223,145,136],.27*gauss((v-176)/11)*gauss(x/20))
# preserve the source's fine skin variations and cosmetic colour around features while rejecting the blurred incident light.
src=np.array(Image.open('work/guide.png').crop((200,0,470,280))).astype('f')
def sample(z):return np.stack([map_coordinates(chan,[v-.5,x+131.3],order=3,mode='nearest') for chan in z.transpose(2,0,1)],axis=-1)
p=sample(src);s=sample(gaussian_filter(src,[6,6,0]))
detail=np.clip(p-s,-28,24)
m=sat((53-a)/14)*sat((v-108)/8)*sat((207-v)/12)
m*=1-sat((15-np.abs(v-122))/6)*sat((23-np.abs(a-28))/5)
c=c+detail*m[...,None]*.6
# lips & eyelid makeup
lips=gauss((v-179.8)/6.)*gauss((a/17)**2)
lipmask=sat((20-a)/3.4)*sat((v-(174.3-1.7*gauss((a-5)/3)+.27*sat((a-6)/4)*(a-6)))/1.15)*sat(((187.8-.022*a*a)-v)/1.8)
c=mix(c,[196,126,121]+.45*detail,np.maximum(lipmask*.93,lips*.82))
c=mix(c,[85,40,38],.87*gauss((v-179.45+.55*gauss((a-6)/3.8))/.64)*sat((21-a)/4))
c=mix(c,[98,56,49],.62*gauss((a-8.3)/2.9)*gauss((v-158.7)/1.26))
xx=np.array([12,15,18,21,25,29,34,37,42,46])
up=np.interp(a,xx,[126,124.3,120.9,118.7,117.1,116.9,117.5,119,121.2,121.6])
low=np.interp(a,xx,[127,125.7,126.4,127.2,127.9,127.7,126.6,125.3,121.8,121.8])
up=122+(up-122)*.84;low=122+(low-122)*.84
w=sat((a-13)/7)*sat((47-a)/7)
c=mix(c,[112,72,62],w*.49*gauss((v-up+3.1)/.8))
c=mix(c,[176,116,99],w*.62*gauss((v-low-1)/1.6))
c=mix(c,[49,26,25],sat((a-13)/5)*sat((47-a)/5)*gauss((v-up+.45)/1.5))
c=mix(c,[193,126,112],.45*gauss((v-low-3.6)/.8)*w)
# brows
brow=np.interp(a,[10,16,25,31,36,40,46,49],[108,107,105.5,104.7,104.6,105,107,108])
bw=sat((a-10)/8)*sat((49-a)/10)
c=mix(c,[52,37,36],.57*bw*gauss((v-brow)/(1.55+bw*1.1)))
# cheek/nose colour variation and fine pore breakup
c=mix(c,[193,130,116],.29*gauss((v-146)/10)*gauss((a-11)/3.9))
c=mix(c,[243,205,188],.22*gauss((v-143)/13)*gauss(x/3.1))
c=mix(c,[195,130,120],.15*gauss((v-132)/5)*gauss((a-28)/17))
c+=rng.normal(size=(*v.shape,1))*2.9
save(c,'skin')
v,u=np.mgrid[0:768,0:768].astype('f');x=(u-384)/21; y=(v-384)/21
r=np.hypot(x,y);theta=np.arctan2(y,x)
c=np.zeros((*r.shape,3))+[216,199,188]
c=mix(c,[192,127,122],sat((r-7)/8)*.51)
q=theta+.032*np.sin(r*1.2+theta*10)
n=np.zeros_like(q)
for i in range(10,238,3):n+=np.sin(q*i+r*np.sin(i*.5)*2+rng.uniform(-3,3))*.019
pigment=np.clip((1+n)*(.77+y*.063)*(.49+.65*gauss((r-4.3)/1.5)),.20,1.34)
brown=np.array([78,56,47])*pigment[...,None]
brown=mix(brown,[27,19,19],sat((r-5.05)/.9))
brown=mix(brown,[15,11,13],sat((3.09-r)/.47))
c=mix(c,brown,sat((6.38-r)/.46))
c=mix(c,[244,242,239],.94*gauss(((x+1.8)**2+(y+2.75)**2)/.54))
c=mix(c,[232,237,243],.55*gauss(((x+2.85)**2+(y+1.85)**2)/.045))
save(c,'iris')

# ear fold tones from the side view. Suppress illumination at the edge of the ear.
z,b=np.mgrid[:512,:512].astype(float)
z=z/5+80; b=b/5-62
side=np.array(Image.open('work/guide.png').crop((918,80,1021,184))).astype(float)
p=np.stack([map_coordinates(k,[z-.5,b+61.5],order=3,mode='nearest') for k in side.transpose(2,0,1)],axis=-1)
c=np.zeros((*b.shape,3))+[230,192,176]
x=b+12
w=sat((12-np.abs(x))/5)*sat((z-119)/6)*sat((161-z)/8)
c=mix(c,p+[25,25,25],w*.72)
save(c,'helix')
