import numpy as np, networkx as nx, itertools as it, time,json
from scipy.optimize import milp,Bounds,LinearConstraint
rng=np.random.default_rng(81)
def run(n,edges,d,c,B):
 m=len(edges); cuts=set((i,) for i in range(n)); t=time.perf_counter(); rounds=0
 while True:
  K=np.array([[int((u in S)!=(v in S)) for u,v in edges] for S in sorted(cuts)])
  mat=np.vstack([np.c_[K,np.zeros_like(K)],np.c_[np.eye(m),-np.eye(m)],np.r_[np.zeros(m),c]])
  r=milp(np.r_[d,np.zeros(m)],integrality=np.r_[np.zeros(m),np.ones(m)],bounds=Bounds(0,1),constraints=LinearConstraint(mat,np.r_[np.ones(len(K)),np.full(m+1,-np.inf)],np.r_[np.full(len(K),np.inf),np.zeros(m),B]),options={'time_limit':8,'mip_rel_gap':0})
  rounds+=1
  if not r.success:return dict(n=n,m=m,status=int(r.status),rounds=rounds,seconds=time.perf_counter()-t)
  G=nx.Graph();G.add_nodes_from(range(n));G.add_weighted_edges_from((u,v,max(0,float(w))) for (u,v),w in zip(edges,r.x[:m])); val,part=nx.stoer_wagner(G)
  if val>=1-1e-7:return dict(n=n,m=m,status=0,rounds=rounds,seconds=time.perf_counter()-t,cost=float(r.fun),mincut=val,cuts=len(cuts))
  S=tuple(sorted(part[0] if 0 not in part[0] else part[1]));assert S not in cuts;cuts.add(S)
rows=[]
for n in [8,12,20,32]:
 for j in range(3):
  edges=sorted(set(tuple(sorted((i,(i+1)%n))) for i in range(n))|set((i,k) for i in range(n) for k in range(i+1,n) if rng.random()<2/n));m=len(edges);d=rng.uniform(.001,.03,m);c=np.ones(m);rows.append(run(n,edges,d,c,n+2))
print(rows);open('/mnt/data/dg_stage_e_scale.json','w').write(json.dumps(rows,indent=2))
