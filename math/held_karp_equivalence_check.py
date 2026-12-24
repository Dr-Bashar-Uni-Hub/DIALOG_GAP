import itertools, numpy as np
from scipy.optimize import linprog
rng=np.random.default_rng(1)
def run(n):
    # random binary distribution over n vertices incl. root 0 (root always 1) -> disagreement semimetric
    K=12; pats=rng.integers(0,2,(K,n)); pats[:,0]=1; w=rng.dirichlet(np.ones(K))
    E=list(itertools.combinations(range(n),2))
    d=np.array([sum(w[k] for k in range(K) if pats[k,i]!=pats[k,j]) for i,j in E])
    cuts=[S for r in range(1,n) for S in itertools.combinations(range(1,n),r)]
    A=[[-1.0 if ((i in S)!=(j in S)) else 0 for i,j in E] for S in cuts]
    cover=linprog(d,A_ub=A,b_ub=-np.ones(len(cuts)),bounds=(0,None)).fun
    # Held-Karp subtour LP: x(delta(v))=2, x(delta(S))>=2, 0<=x<=1
    Aeq=[[1.0 if v in e else 0 for e in E] for v in range(n)]
    hk=linprog(d,A_ub=A,b_ub=-2*np.ones(len(cuts)),A_eq=Aeq,b_eq=2*np.ones(n),bounds=(0,1)).fun
    return cover, hk/2
mx=0
for t in range(60):
    c,h=run(int(rng.integers(4,8))); mx=max(mx,abs(c-h))
print("max |W - HK/2| over 60 random cut-semimetric instances:",mx)
