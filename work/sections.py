import json,numpy as np
from PIL import Image
im=np.array(Image.open('work/guide.png'),dtype=float)
res={}
for name,d in json.load(open('work/sections.json')).items():
 a,b=(0,664) if name=='front' else (664,1328)
 rows=[]
 for y,q in d.items():
  y=int(y);pts=im[y,a:b]
  chosen=np.where((pts.mean(1)<151)|(pts[:,0]-pts[:,2]>16))[0]
  if len(chosen)==0: continue
  u,v=int(chosen[0])+a,int(chosen[-1])+a;delta=np.round(np.array(q)-[u,v],3)
  rows.append(dict(v=y,ref=[u,v],mesh=q,error=delta.tolist()))
 diff=np.abs([r['error'] for r in rows])
 res[name]=dict(n_rows=len(rows),mean=float(np.mean(diff)),p95=float(np.percentile(diff,95)),max=float(np.max(diff)),rows=rows)
 print(name,res[name]['mean'],res[name]['p95'],res[name]['max'],sorted(rows,key=lambda x:max(map(abs,x['error'])))[-2:])
json.dump(res,open('work/comparison.json','w'),indent=2)
