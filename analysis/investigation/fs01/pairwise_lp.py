# FS01 empirical check: how much can complete pairwise information say about R?
# Exact Hailperin-type atom LP over the 2^13 response patterns, using strict scorer labels.
import sys, json, gzip, itertools, numpy as np
from scipy.optimize import linprog
from scipy.sparse import lil_matrix
sys.path.insert(0,'kit'); import dg2
H=dg2.FRAME13; m=len(H)
def load(path):
    out={}
    for l in gzip.open(path,'rt'):
        r=json.loads(l)
        if r['history'] in H and r['k']==0:
            out.setdefault((r['model'],r['dataset']),{}).setdefault(r['task_id'],{})[r['history']]=1 if r['label']==1 else 0
    return out
cells={**load('data/main/scored.jsonl.gz'),**load('data/replication/replication_scored.jsonl.gz')}
pats=np.array(list(itertools.product([0,1],repeat=m)),dtype=np.int8)  # 8192 x 13
res={}
for key,d in sorted(cells.items()):
    X=np.array([[d[t][h] for h in H] for t in sorted(d) if len(d[t])==m])
    n=len(X); R=X.prod(1).mean(); A=X.mean()
    rows=[];b=[]
    rows.append(np.ones(len(pats))); b.append(1.0)
    for i in range(m): rows.append(pats[:,i].astype(float)); b.append(X[:,i].mean())
    for i,j in itertools.combinations(range(m),2): rows.append((pats[:,i]&pats[:,j]).astype(float)); b.append((X[:,i]&X[:,j]).mean())
    Aeq=np.array(rows); c=pats.prod(1).astype(float)
    lo=linprog(c,A_eq=Aeq,b_eq=b,bounds=(0,None),method='highs').fun
    hi=-linprog(-c,A_eq=Aeq,b_eq=b,bounds=(0,None),method='highs').fun
    union=max(0,1-sum(1-X[:,i].mean() for i in range(m)))
    res['|'.join(key)]={'n':n,'A':round(A,4),'R':round(R,4),'union_lower':round(union,4),'pairwise_LP_lower':round(lo,4),'pairwise_LP_upper':round(hi,4),'min_single_acc':round(X.mean(0).min(),4)}
    print(key, res['|'.join(key)],flush=True)
json.dump(res,open('analysis/investigation/fs01/pairwise_lp_results.json','w'),indent=2)
