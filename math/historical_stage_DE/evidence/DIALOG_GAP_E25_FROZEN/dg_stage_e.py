import itertools as it, numpy as np, json, time
from scipy.optimize import milp, linprog, Bounds, LinearConstraint
rng=np.random.default_rng(20261209)
def matrices(n,edges):
 X=np.array(list(it.product([0,1],repeat=n-1))); X=np.column_stack([np.ones(len(X),int),X]); return X,np.array([abs(X[:,i]-X[:,j]) for i,j in edges]).T

def solve(n,edges,d,c,B):
 X,A=matrices(n,edges); m=len(edges); K=A[~X.all(axis=1)]
 # w<=y; budget; cut constraints
 mat=np.vstack([np.column_stack([K,np.zeros_like(K)]),np.column_stack([np.eye(m),-np.eye(m)]),np.r_[np.zeros(m),c]])
 lo=np.r_[np.ones(len(K)),np.full(m+1,-np.inf)]; hi=np.r_[np.full(len(K),np.inf),np.zeros(m),B]
 res=milp(np.r_[d,np.zeros(m)],integrality=np.r_[np.zeros(m),np.ones(m)],bounds=Bounds(0,1),constraints=LinearConstraint(mat,lo,hi),options={'mip_rel_gap':0})
 if res.status==2:return 0.
 assert res.success,res.message
 return max(0,1-res.fun)
def oracle(n,edges,d,c,B):
 X,A=matrices(n,edges); obj=X.all(axis=1).astype(float); best=0.; count=0
 for mask in it.product([False,True],repeat=len(edges)):
  mask=np.array(mask); 
  if c[mask].sum()>B:continue
  r=linprog(obj,A_ub=A[:,mask].T,b_ub=d[mask],A_eq=np.ones((1,len(X))),b_eq=[1],bounds=(0,None),method='highs'); assert r.success
  best=max(best,r.fun);count+=1
 return best,count
rows=[]
for n in range(3,6):
 for j in range(12):
  edges=[(i,k) for i in range(n) for k in range(i+1,n) if rng.random()<.65] or [(0,1)]
  d=rng.uniform(0,.35,len(edges));c=rng.integers(1,5,len(edges));B=int(rng.integers(1,c.sum()+1)); t=time.perf_counter();a=solve(n,edges,d,c,B); t1=time.perf_counter();b,k=oracle(n,edges,d,c,B);t2=time.perf_counter(); assert abs(a-b)<1e-7
  rows.append(dict(n=n,edges=edges,d=d.tolist(),c=c.tolist(),B=B,milp=a,oracle=b,subsets=k,milp_seconds=t1-t,oracle_seconds=t2-t1))
# fixed-sample simultaneous bounds, selected certificate after seeing all bounds
# three real vertices + always-correct virtual anchor; all six pair edges
n=4;edges=list(it.combinations(range(n),2)); X,A=matrices(n,edges); K=A[~X.all(axis=1)]; probs=np.array([.02,.03,.04,.01,.02,.03,.05,.80]); probs/=probs.sum(); true=probs[-1]; alpha=.05; N=200; failures=0; simultaneous_failures=0; vals=[]
for j in range(1000):
 counts=rng.multinomial(N,probs); u=np.minimum(1,counts@A/N+np.sqrt(np.log(len(edges)/alpha)/(2*N))); simultaneous_failures+=int(np.any(probs@A>u)); lp=linprog(u,A_ub=-K,b_ub=-np.ones(len(K)),bounds=(0,1),method='highs'); val=max(0,1-lp.fun); failures+=int(val>true+1e-9);vals.append(val)
out=dict(seed=20261209,selection=rows,statistical=dict(trials=1000,N=N,alpha=alpha,true_reliability=true,failures=failures,simultaneous_failures=simultaneous_failures,mean_bound=float(np.mean(vals))))
open('/mnt/data/dg_stage_e_results.json','w').write(json.dumps(out,indent=2));print(len(rows),sum(r['subsets'] for r in rows),max(abs(r['milp']-r['oracle']) for r in rows),sum(r['milp_seconds'] for r in rows),sum(r['oracle_seconds'] for r in rows),out['statistical'])
