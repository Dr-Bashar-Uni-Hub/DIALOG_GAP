import numpy as np
from scipy.optimize import linprog
from itertools import product
import json
rng=np.random.default_rng(4655)
err=[]; dp_err=[]
for n in range(2,7):
 for trial in range(40):
  X=np.array(list(product([0,1],repeat=n))); edges=[(i,j) for i in range(n) for j in range(i+1,n) if rng.random()<.5]; anchors=[i for i in range(n) if rng.random()<.5] or [0]
  A=np.array([1-X[:,i] for i in anchors]+[abs(X[:,i]-X[:,j]) for i,j in edges]); b=rng.uniform(0,.5,len(A)); obj=X.all(axis=1).astype(float)
  oracle=linprog(obj,A_ub=A,b_ub=b,A_eq=np.ones((1,len(X))),b_eq=[1],bounds=(0,None),method='highs')
  cuts=A[:,~X.all(axis=1)].T
  lp=linprog(b,A_ub=-cuts,b_ub=-np.ones(len(cuts)),bounds=(0,None),method='highs')
  val=max(0,1-lp.fun) if lp.success else 0
  assert oracle.success; err.append(abs(val-oracle.fun))
for trial in range(300):
 blocks=[]
 for _ in range(int(rng.integers(1,5))):
  m=int(rng.integers(3,7)); d=rng.uniform(0,.3,m); c=rng.integers(1,8,m); D=sum(d); C=sum(c)
  blocks.append([(int(C),min(D-max(d),D/2))]+[(int(C-c[i]),D-d[i]) for i in range(m)])
 B=int(rng.integers(1,100)); dp={0:0.}
 for block in blocks:
  nxt={}
  for cost,v in dp.items():
   for a,b in block:
    if cost+a<=B:nxt[cost+a]=min(nxt.get(cost+a,float('inf')),v+b)
  dp=nxt
 brute=min((sum(x[1] for x in p) for p in product(*blocks) if sum(x[0] for x in p)<=B),default=float('inf')); got=min(dp.values(),default=float('inf'))
 assert np.isinf(brute)==np.isinf(got)
 dp_err.append(0 if np.isinf(brute) else abs(brute-got))
result={'seed':4655,'multi_anchor_cases':len(err),'multi_anchor_max_error':max(err),'dp_cases':len(dp_err),'dp_max_error':max(dp_err)}
assert max(err)<1e-8 and max(dp_err)<1e-8
print(json.dumps(result,indent=2))
