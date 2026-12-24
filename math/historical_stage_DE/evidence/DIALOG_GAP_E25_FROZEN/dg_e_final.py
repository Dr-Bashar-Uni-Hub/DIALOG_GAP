import numpy as np, itertools as it, json, time
from scipy.optimize import linprog
from scipy.stats import beta
rng=np.random.default_rng(20261210)
rows=[]
for n in [3,5,8]:
 X=np.array(list(it.product([0,1],repeat=n))); X=np.c_[np.ones(len(X)),X]; edges=list(it.combinations(range(n+1),2)); A=np.array([abs(X[:,i]-X[:,j]) for i,j in edges]).T; K=A[:-1]; m=len(edges)
 for kind in ['concentrated','independent','mixed']:
  p=np.zeros(len(X)); p[-1]=.8
  if kind=='concentrated':p[0]=.2
  elif kind=='independent':
   q=.8**(1/n); p=np.prod(np.where(X[:,1:]==1,q,1-q),axis=1)
  else:p[:-1]=.2*rng.dirichlet(np.ones(len(X)-1))
  for N in [200,1000]:
   vals=[]; bad=[0,0]; simultaneous=[0,0]
   for _ in range(100):
    counts=rng.multinomial(N,p)@A; h=np.minimum(1,counts/N+np.sqrt(np.log(m/.05)/(2*N))); cp=np.ones(m); ix=counts<N; cp[ix]=beta.ppf(1-.05/m,counts[ix]+1,N-counts[ix]); v=[]
    for j,u in enumerate([h,cp]):
     r=linprog(u,A_ub=-K,b_ub=-np.ones(len(K)),bounds=(0,1),method='highs'); assert r.success; z=max(0,1-r.fun); v.append(z); bad[j]+=int(z>p[-1]+1e-8); simultaneous[j]+=int(np.any(p@A>u+1e-10))
    vals.append(v)
   rows.append(dict(n=n,kind=kind,N=N,true=float(p[-1]),mean=np.mean(vals,axis=0).tolist(),bad=bad,simultaneous=simultaneous,raw=vals))
# allocation: exact continuous penalty ratios, random weights and costs
rat=[]
for _ in range(500):
 a=rng.lognormal(0,1,10); c=rng.integers(1,8,10); B=10000; uniform=np.full(10,B/c.sum()); opt=B*(a/c)**(2/3)/sum(a**(2/3)*c**(1/3)); rat.append(float(sum(a/np.sqrt(opt))/sum(a/np.sqrt(uniform))))
out=dict(seed=20261210,coverage=rows,allocation_ratios=rat);open('/mnt/data/dg_e_final_results.json','w').write(json.dumps(out,indent=2));print('coverage',len(rows)*100,'mean',np.mean([r['mean'] for r in rows],axis=0),'bad',np.sum([r['bad'] for r in rows],axis=0),'simultaneous',np.sum([r['simultaneous'] for r in rows],axis=0),'allocation',np.mean(rat),max(rat))
