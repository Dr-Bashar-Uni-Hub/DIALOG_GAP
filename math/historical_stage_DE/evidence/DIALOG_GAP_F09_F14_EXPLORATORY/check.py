import json,zipfile,glob,hashlib,itertools
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.stats import beta
p=Path('/mnt/data'); z=zipfile.ZipFile(next(p.glob('DIALOG_GAP_pilot-*.zip'))); raw=[json.loads(x) for x in z.read(next(n for n in z.namelist() if n.endswith('responses.jsonl'))).splitlines()]; rows=[json.loads(x) for x in (p/'DG_F08P/labels.jsonl').read_text().splitlines()]; assert len(raw)==len(rows)==800
assert all(all(a[k]==b[k] for k in a) for a,b in zip(raw,rows))
E=list(itertools.combinations(range(8),2)); cuts=np.array([[int(((s>>u)&1)!=((s>>v)&1)) for u,v in E]+[int(s&1)] for s in range(1,256)])
def lower(k,n,a=.05): return float(beta.ppf(a,k,n-k+1)) if k else 0.
def upper(k,n,a): return np.where(k==n,1,beta.ppf(1-a,k+1,n-k))
def weights(X,ix):
 d=np.array([(X[:,u]!=X[:,v]).mean() for u,v in E]+[(1-X[:,0]).mean()]); sol=linprog(d[ix],A_ub=-cuts[:,ix],b_ub=-np.ones(255),bounds=(0,None),method='highs'); assert sol.success; return sol.x
# Fixed graph weights: anchor plus half cycle; union bound on expected weighted loss, Hoeffding on paired task losses.
cycle=[i for i,(u,v) in enumerate(E) if v==u+1 or (u,v)==(0,7)]+[28]; w=np.array([.5]*8+[1]); assert (cuts[:,cycle]@w>=1).all()
def features(X):return np.column_stack([(X[:,u]!=X[:,v]) for u,v in E]+[1-X[:,0]])
res={}; rng=np.random.default_rng(20261211)
for d in sorted({r['dataset'] for r in rows}):
 a=[r for r in rows if r['dataset']==d]; g={(r['task_hash'],r['history']):r for r in a}; ids=sorted({r['task_hash'] for r in a}); assert len(g)==400
 X=np.array([[int(g[t,h]['v2']==1) for h in range(8)] for t in ids]); F=features(X); Y=X.prod(1); L=F[:,cycle]@w; assert np.all(L>=1-Y); B=5
 # clipping is valid for paired observations; equivalent to detecting any disagreement or anchor failure, i.e. direct outcome
 assert np.array_equal(np.minimum(L,1),1-Y)
 # independent train/test splits, exploratory repeated splits not independent experiments
 splits=[]
 for _ in range(200):
  i=rng.permutation(50); tr,te=i[:25],i[25:]; ww=weights(X[tr],list(range(29))); l=F[te]@ww; assert np.all(l>=1-Y[te]-1e-8); b=float(np.max(cuts@ww)); conf=max(0,1-l.mean()-b*np.sqrt(np.log(20)/(2*25))); splits.append([conf,lower(int(Y[te].sum()),25)])
 # Equal response budget: disjoint pair cohorts vs full histories, 400 calls. 29 evidence streams incl anchor, 7 tasks each (399 calls).
 # empirical rates simulation, independent draws from pilot empirical distribution, not new model calls.
 sims=[]
 for _ in range(500):
  k=np.array([F[rng.integers(50,size=7),j].sum() for j in range(29)]); u=upper(k,7,.05/29); sol=linprog(u,A_ub=-cuts,b_ub=-np.ones(255),bounds=(0,None),method='highs'); assert sol.success
  direct=lower(int(Y[rng.integers(50,size=50)].sum()),50); sims.append([max(0,1-sol.fun),direct])
 res[d]={'A':float(X.mean()),'R':float(Y.mean()),'unresolved':sum(r['v2'] is None for r in a),'fixed_cycle_joint_hoeffding':max(0,1-L.mean()-B*np.sqrt(np.log(20)/100)),'fixed_cycle_plugin':max(0,1-L.mean()),'direct_lower':lower(int(Y.sum()),50),'split_mean':np.mean(splits,0).tolist(),'split_positive':(np.array(splits)>0).sum(0).tolist(),'equal_call_sim_mean':np.mean(sims,0).tolist(),'equal_call_sim_positive':(np.array(sims)>0).sum(0).tolist(),'equal_call_sim_n':500}
(p/'DG_F09_F14/results.json').write_text(json.dumps(res,indent=2)); print(json.dumps(res,indent=2))
