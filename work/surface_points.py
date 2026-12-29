from scipy.spatial import cKDTree
import numpy as np,json
data=np.load('work/ts_v.npz')
def errors(a,b):
 d1=cKDTree(b).query(a)[0]
 d2=cKDTree(a).query(b)[0]
 return [float(d1.max()),float(d2.max())]
res={name[1:]:errors(data[name],data['b'+name[1:]]) for name in data if name[0]=='a'}
print(max(max(t) for t in res.values()),len(res))
json.dump(res,open('work/vertex_check.json','w'),indent=1,ensure_ascii=False)
