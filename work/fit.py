from analyze import *
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
# Reference frame: 1500 high. All points are DESIGN constraints in image space.
mid={3063:(-70,207.5),3066:(-57,206),3067:(-51,207),3068:(-49,209),3069:(-84,211),3070:(-90,210),3071:(-96,207),3072:(-98.5,203),3073:(-99,199),3074:(-98.4,195),3076:(-98.8,191),3078:(-100.2,188.6),3080:(-104.4,186.5),3081:(-105.2,184.4),3082:(-104.8,181),3083:(-102,179.5),3101:(-102.3,179.45),3102:(-105.6,179),3103:(-109.2,177.4),3104:(-109.2,174.8),3105:(-107.3,171.8),3106:(-105.7,167.5),3107:(-105,163),3108:(-106,161),3109:(-112,158),3110:(-117,155),3111:(-118.5,151.7),3112:(-117,147.3),3113:(-113.8,143.3),3114:(-111,139.4),3115:(-108,135),3116:(-105.3,130.8),3117:(-101,122),3118:(-100.5,117.7),3119:(-102.7,112.1),3120:(-104.5,106.6),3121:(-105.1,100),3123:(-104,87),3125:(-100,75),3127:(-94,64),3129:(-84,53),3131:(-66,38),3133:(-38,26.5),3134:(-22,23.8),3135:(20,30),3136:(35,38),3137:(54,62),3138:(62,94),3139:(58,132),3140:(51,148),3142:(42,163),3151:(36,182),3152:(33,197),3153:(32,209),3154:(32,224),3155:(34,240),3156:(40,256),3141:(-47,212),3145:(-45,220),3146:(-44,235),3147:(-43,252)}
targets={i:(0,*p) for i,p in mid.items()}
targets.update({
# eye, orbital support and surrounding temporal planes
3061:(13,-92,124),1835:(15,-91.8,125.7),1821:(16.2,-92,125.9),1809:(20.7,-93,127.2),1810:(26.6,-93,127.9),1811:(30,-92,127.6),1812:(35.6,-89.7,126),
1900:(41.5,-84,121.5),1815:(37,-88.5,119.2),1814:(33.7,-91.2,117.7),1818:(29,-93,116.9),2404:(25.3,-93.8,117.1),1813:(21.1,-93.7,118.6),1819:(18,-92.8,120.6),1850:(15,-92.4,124),
2103:(25.5,-94.7,113.6),2117:(25.7,-94.4,131.3),2111:(20,-102,104.8),2125:(34,-94,95),1910:(40.5,-89,111),2049:(47.3,-81,105),2177:(63,-40,118),2184:(65,-18,109),1875:(65,-24,81),2218:(56,1,50),2205:(49,-40,48),2359:(23,-74,49),2255:(28,-89,72),
# nose, cheek, ear and jaw
2032:(8.1,-113.1,154.2),1873:(14.1,-102,156.3),2035:(14.8,-96,156.9),1902:(12.6,-96.2,160.8),2367:(3.3,-109,157.5),2363:(5.9,-104.5,156.7),1976:(22.5,-94.5,144.1),
2166:(58.4,-59,141.5),2167:(59,-53,145),2246:(59.3,-46,145),2247:(61.3,-46,129.6),2183:(47,-74,164),3003:(56.8,-55,151),
2850:(71,-15,107),2854:(74,-4,110),2835:(74.1,0,124),2814:(70,-7,144),2809:(66,-17,155),2846:(69,-21,112),
# lips
1887:(4.6,-109.6,173.1),2003:(8.3,-108.7,173.7),2057:(12.2,-106,175),1948:(15.4,-102.6,176.2),2043:(19.7,-97.7,178.2),2681:(18.8,-96.7,179.6),2487:(17.6,-98.4,179.6),2030:(4,-105.7,178.9),2065:(7.3,-105,178.7),1885:(12.9,-102.4,179),
2497:(4.4,-104.5,184.5),2496:(8.2,-103.8,184.1),2495:(11.6,-102.1,183.6),1952:(12.3,-101.6,185.7),2075:(16.1,-98.1,185),
# chin, neck
2079:(9,-97,199.2),1922:(15.5,-94.5,199),1870:(16.8,-88.7,205.4),2063:(12,-83.4,208.3),2165:(14.7,-75.1,206.6),2164:(21.9,-72.9,203.7),2163:(26.7,-71,199.8),2168:(32.6,-69.3,195.6),2172:(36,-52,192),2173:(30.6,-54.8,197.6),2241:(41.3,-45,186),2161:(48.1,-34.5,175),2530:(48,-25.1,175.1),2471:(27.1,-31,181.5),
})
# scale reference-vs-cage comparison and thin plate warp
neg=cKDTree(verts)
S=[];T=[];ids=[]
for i,(x,y,z) in targets.items():
 p=verts[i]
 for sign in ([1,-1] if x else [1]):
  j=i if sign==1 else neg.query(p*[-1,1,1])[1]
  S.append(verts[j]);T.append([sign*x,y,z]);ids.append(int(j))
S=np.array(S);T=np.array(T)
json.dump(dict(frame='x=u_front-332, y=u_side-980, v=1480-Z; 1500px normalized image',source='mesh3242.json',targets=targets,control='regularized thin plate spline / symmetric pairs',budget=30,tolerance_px={'face':2,'hair':7,'uniform':10},guard='face -Y, body +Y, no animation'),open('work/constraints.json','w'),indent=2)
P=verts.copy()
A=np.array([[.76,0,0],[0,.78,0],[0,0,-.726]])
b=np.array([0,7,344])
prior=P@A+b
def fit(smooth):
 return prior+RBFInterpolator(S,T-S@A-b,smoothing=smooth,kernel='thin_plate_spline')(P)
def measure(p):
 d=np.linalg.norm(p[ids]-T,axis=1);return dict(mean=float(d.mean()),p95=float(np.quantile(d,.95)),max=float(d.max()))
results={'prior':measure(prior)}
for s in [80,25,8,3]:
 Q=fit(s);results[str(s)]=measure(Q)
print(results)
# circular transition to neckline. Keep the collar area compact.
x,y,z=P.T; a=np.clip((188-z)/43,0,1); a=a*a*(3-2*a)
for i in np.where(a>0)[0]:
 r=np.hypot(x[i],y[i]+5)
 if r>1:
  w=a[i]; Q[i,:2]=(1-w)*Q[i,:2]+w*np.array([x[i]*37.7/r,-6+(y[i]+5)*38/r])
# narrower nape arcs and round jaw line
ax=np.abs(Q[:,0]); dep=Q[:,1]; h=Q[:,2]
def ramp(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
b=ramp((h-148)/43)*ramp((dep+63)/46)*ramp((242-h)/26)
Q[:,0]*=1-.218*b
Q[:,0]*=1-.058*ramp((h-145)/42)*ramp((-dep-34)/26)
# seat the upper lid, relax lower rim and shorten the eye fissure in profile.
b=ramp((ax-9)/10)*ramp((51-ax)/9)*ramp((-dep-63)/18)*np.exp(-((h-122.)/10.3)**4)
Q[:,2]-=b*(h-122)*.158
Q[:,1]-=b*(.78*np.exp(-((h-117)/2.9)**2))
Q[:,0]-=b*(ax-27)*np.sign(Q[:,0])*.052
Q[:,0]+=1.8
# remove shoulder portion below collar
keep=np.where(Q[:,2]<269)[0]; mapping={i:j for j,i in enumerate(keep)}
newfaces=[[mapping[i] for i in f] for f in faces if all(i in mapping for i in f)]
json.dump(dict(v=Q[keep].tolist(),faces=newfaces,indices=mapping if False else list(map(int,keep))),open('work/head.json','w'))
json.dump(results,open('work/fit_error.json','w'),indent=2)
# overlay
im=Image.open('work/head_input.png').convert('RGBA').resize((1488,690));dr=ImageDraw.Draw(im,'RGBA')
for side in [0,1]:
 def uv(i):
  a,b,c=Q[i];return ((b+388 if side else a+122)*3,(c+9*side)*3)
 for i,j in e:
  if (Q[i,1]<-55 if not side else Q[i,0]>0) and i in mapping and j in mapping:dr.line([uv(i),uv(j)],fill=(20,200,225,82))
 for i in ids:
  u,v=uv(i);dr.ellipse((u-2,v-2,u+2,v+2),'#ff5656')
im.save('work/landmarks.png')
