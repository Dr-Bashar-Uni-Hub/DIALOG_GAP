import numpy as np,json,itertools
from pathlib import Path
from scipy.optimize import linprog
from scipy.stats import beta
p=Path('/mnt/data'); rows=[json.loads(s) for s in (p/'DG_F08P/labels.jsonl').read_text().splitlines()]; rng=np.random.default_rng(1415)
V=np.array(list(itertools.product([0,1],repeat=8))); Y=V.prod(1); E=list(itertools.combinations(range(8),2)); F=np.column_stack([1-V[:,0]]+[V[:,i]!=V[:,j] for i,j in E]);
def bounds(A,b):
 a=np.vstack([np.ones(256),A.T]); b=np.r_[1,b]; l=linprog(Y,A_eq=a,b_eq=b,bounds=(0,None)); u=linprog(-Y,A_eq=a,b_eq=b,bounds=(0,None)); assert l.success and u.success; return [l.fun,-u.fun]
def low(k,n,a=.05):return beta.ppf(a,k,n-k+1) if k else 0.
def upper(k,n,a):return np.where(k==n,1,beta.ppf(1-a,k+1,n-k))
res={}
for d in sorted(set(r['dataset'] for r in rows)):
 g={(r['task_hash'],r['history']):r for r in rows if r['dataset']==d}; ids=sorted(set(t for t,h in g)); X=np.array([[int(g[t,h]['v2']==1) for h in range(8)] for t in ids]); T=np.array([[g[t,h]['input_tokens']+g[t,h]['output_tokens'] for h in range(8)] for t in ids]); f=np.column_stack([1-X[:,0]]+[X[:,i]!=X[:,j] for i,j in E]); y=X.prod(1); b=f.mean(0); pair=np.column_stack([1-V]+[(1-V[:,i])*(1-V[:,j]) for i,j in E]); px=np.column_stack([1-X]+[(1-X[:,i])*(1-X[:,j]) for i,j in E]); out={'A':X.mean(),'R':y.mean(),'exact_aggregate_interval':bounds(F,b),'all_marginals_and_pair_joint_interval':bounds(pair,px.mean(0)),'hybrid_intervals':{}}
 for m in [2,3,4,6,8]:
  h=V[:,:m].prod(1); out['hybrid_intervals'][m]=bounds(np.column_stack([F,h]),np.r_[b,X[:,:m].prod(1).mean()])
 # fixed pilot-informed allocation; resampling from pilot distribution, not independent confirmation
 cuts=F[Y==0]; cost=np.r_[T[:,0].mean(),[T[:,i].mean()+T[:,j].mean() for i,j in E]]; sol=linprog(b,A_ub=-cuts,b_ub=-np.ones(len(cuts)),bounds=(0,None)); assert sol.success; w=sol.x; active=np.flatnonzero(w>1e-8); budget=T.sum(); alloc=(w[active]/cost[active])**(2/3); n=np.maximum(1,np.floor(budget*alloc/(alloc@cost[active])).astype(int)); assert n@cost[active]<=budget+1e-8
 sim=[]
 for _ in range(500):
  k=np.array([f[rng.integers(len(X),size=nn),j].sum() for j,nn in zip(active,n)]); u=upper(k,n,.05/len(n)); cert=max(0,1-w[active]@u); direct=low(int(y[rng.integers(len(X),size=50)].sum()),50); sim.append([cert,direct])
 out.update({'token_budget_expected':int(budget),'allocated_expected_tokens':float(n@cost[active]),'active_streams':active.tolist(),'weights':w[active].tolist(),'allocation':n.tolist(),'simulation_mean':np.mean(sim,0).tolist(),'simulation_positive':(np.array(sim)>0).sum(0).tolist()});res[d]=out
(p/'DG_F15/results.json').write_text(json.dumps(res,indent=2)); print(json.dumps(res,indent=2))
