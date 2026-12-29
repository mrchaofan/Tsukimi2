import numpy as np,json,collections
data=json.load(open('work/mesh3242.json')); verts=np.array(data['v'])*1000; faces=data['faces']
e=collections.Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]))
if __name__=='__main__':
 print('bounds ',verts.min(0),verts.max(0)); print('midline')
 ids=[i for i,(x,y,z) in enumerate(verts) if abs(x)<.01]
 print(' '.join('%s:%.1f,%.1f'%(i,*verts[i,1:]) for i in sorted(ids,key=lambda i:-verts[i,2]) if verts[i,2]>130))
 print("open edges")
 S={i for edge,c in e.items() if c==1 for i in edge}
 while S:
  a=[S.pop()]
  while any(((a[-1] in pair) and c==1 and (sum(pair)-a[-1] in S)) for pair,c in e.items()):
   a.append(next(sum(pair)-a[-1] for pair,c in e.items() if a[-1] in pair and c==1 and (sum(pair)-a[-1] in S)));S.discard(a[-1])
  print(len(a),verts[a].min(0),verts[a].max(0),a[:25])
