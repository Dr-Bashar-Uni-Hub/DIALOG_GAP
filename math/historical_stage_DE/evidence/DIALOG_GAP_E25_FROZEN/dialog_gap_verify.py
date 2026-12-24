import numpy as np
from scipy.optimize import linprog
from itertools import combinations,product
rng=np.random.default_rng(42)
count=0; err=0; strict=0
for n in range(2,8):
 X=np.array(list(product([0,1],repeat=n))); E=list(combinations(range(n),2)); D=np.array([X[:,i]!=X[:,j] for i,j in E],float)
 for _ in range(60):
  p=rng.random(); d=rng.random(len(E))*.35
  a=linprog(np.all(X==1,axis=1).astype(float),A_ub=D,b_ub=d,A_eq=np.vstack([np.ones(len(X)),X[:,0]]),b_eq=[1,p],bounds=(0,None),method='highs')
  mask=(X[:,0]==1)&(~np.all(X==1,axis=1)); b=linprog(-np.ones(mask.sum()),A_ub=D[:,mask],b_ub=d,bounds=(0,None),method='highs')
  pred=max(0,p+b.fun); err=max(err,abs(a.fun-pred)); count+=1
print(count,err)
