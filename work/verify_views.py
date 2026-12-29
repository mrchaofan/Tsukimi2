from pathlib import Path
import sys, json,hashlib, numpy as np
from PIL import Image
sys.path.append('.agents/skills/blender-portrait-fit/scripts')
from fit_view import fit_view
from check_references import audit
d=json.load(open('work/head.json')); xyz={i:[x-1.8,122-z,-y] for i,(x,y,z) in zip(d['indices'],d['v'])}
# Reference readings in the normalized working plates, before conversion back to the original pixel grid.
p={
'front':[(3061,'eye',346,125),(1900,'eye',374,121),(-3061,'eye',317,125),(-1900,'eye',289,122),(3111,'nose',331,153),(1873,'nose',345,158),(-1873,'nose',318,158),(3101,'mouth',332,179),(2681,'mouth',351,179),(-2681,'mouth',313,179),(2850,'ear',402,108),(2809,'ear',395,154),(-2850,'ear',261,109),(3069,'chin',332,211)],
'profile':[(1900,'eye',897,126),(3111,'nose',862,158),(3118,'nose',878,125),(1873,'nose',882,162),(3104,'mouth',871,181),(3081,'mouth',875,191),(2681,'mouth',888,186),(2850,'ear',969,117),(2809,'ear',960,166),(2835,'ear',981,134),(3073,'chin',881,207),(3069,'chin',895,219)],
'oblique':[(3061,'eye',226,272),(1900,'eye',280,263),(-3061,'eye',175,274),(3111,'nose',161,339),(1873,'nose',218,346),(3101,'mouth',184,394),(3104,'mouth',174,389),(2681,'mouth',237,399),(2850,'ear',426,243),(2835,'ear',451,288),(2809,'ear',399,350),(3069,'chin',217,470)]}
views=[];results={}
for name,items in p.items():
 points=[]
 scale=1312/620 if name=='oblique' else 1536/1500
 for i,g,x,y in items:
  a,b,c=xyz[abs(i)]
  points.append(dict(id=str(i),group=g,xyz=[-a if i<0 else a,b,c],uv=[(x+.5)*scale-.5,(y+.5)*scale-.5],sigma=scale*(5.5 if name=='oblique' else 2.5),role='check' if g=='chin' else 'fit'))
 rec=dict(view=name,points=points,requested={'yaw':{'front':0,'profile':90,'oblique':45}[name],'elevation':0})
 r=fit_view(rec);r['input']=rec;results[name]=r
 a=r['free'];cam={k:a[k] for k in ['yaw','elevation','roll']}
 for key in ['yaw','elevation']:
  vals=[v[key] for v in [a,*r['leave_out'].values()] if v]
  cam[key+'_range']=[min(vals)-1,max(vals)+1]
 cam.update(stable=bool(abs(cam['roll'])<15 and np.ptp(cam['yaw_range'])<22),proof='work/calibration.json#'+name)
 print(name,cam,'rms',a['fit_rms_px'])
 parts={'front':['eyes.distance','mouth.width','nose.width','jaw','bob','brow','moon','pleats','socks','heels'],'profile':['eye.depth','nose.profile','lips.profile','ear','bob','jaw','pins','scarf','shoes'],'oblique':['jaw','ear','pins','cheek','lashes']}[name]
 views.append(dict(id=name,kind='ai',origin='supplement' if name=='oblique' else 'original',pixels=name,mirrored=False,crop={'front':[0,0,680,1536],'profile':[680,0,1360,1536],'oblique':[0,0,1312,1199]}[name],baseline_visible=True,camera=cam,parts={k:'DESIGN' for k in parts},inputs=['front','profile'] if name=='oblique' else []))
files=[]
for n,path,regions in [('A','参考图.png',['front','profile']),('B','work/oblique.png',['oblique'])]:
 files.append(dict(id=n,path=path,digest=hashlib.sha256(Path(path).read_bytes()).hexdigest(),size=list(Image.open(path).size),regions=regions))
registry=dict(scope='full',required_parts=['eyes.distance','nose.profile','jaw','ear','bob','pins'],files=files,views=views)
for n,o in [('calibration',results),('registry',registry),('coverage',audit(registry))]:json.dump(o,open('work/'+n+'.json','w'),indent=2,ensure_ascii=False)
print(audit(registry))
