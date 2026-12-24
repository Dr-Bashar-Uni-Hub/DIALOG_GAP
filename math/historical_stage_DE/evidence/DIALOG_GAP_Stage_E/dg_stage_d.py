import itertools as it, numpy as np, networkx as nx
from scipy.optimize import linprog
rng=np.random.default_rng(42)
def lp(g):
 n=list(g); e=list(g.edges); a=[ [int((u in s)!=(v in s)) for u,v in e] for k in range(1,len(n)) for ss in it.combinations(n[1:],k) for s in [set(ss)]]
 if not e:return 0 if len(n)==1 else np.inf
 r=linprog([g[u][v]['d'] for u,v in e],A_ub=-np.array(a),b_ub=-np.ones(len(a)),bounds=(0,1),method='highs');return r.fun if r.success else np.inf
def cycle(g):
 d=[a['d'] for _,_,a in g.edges(data=True)];return min(sum(d)-max(d),sum(d)/2)
err=[]; ce=[]
for n in range(3,9):
 for j in range(20):
  g=nx.random_labeled_tree(n,seed=int(rng.integers(2**30))) if hasattr(nx,'random_labeled_tree') else nx.random_tree(n,seed=int(rng.integers(2**30)))
  for u,v in it.combinations(range(n),2):
   if rng.random()<.18:g.add_edge(u,v)
  for u,v in g.edges:g[u][v]['d']=float(rng.random())
  err.append(abs(lp(g)-sum(lp(g.subgraph(b)) for b in nx.biconnected_components(g))))
  h=nx.cycle_graph(n)
  for u,v in h.edges:h[u][v]['d']=float(rng.random())
  ce.append(abs(lp(h)-cycle(h)))
print('block',len(err),max(err),'cycle',len(ce),max(ce))
# Unit-cost cactus selection: compare closed-form gains with exhaustive LP.
errs=[]
for j in range(30):
 g=nx.Graph(); g.add_edges_from([(0,1),(1,2),(2,0),(2,3),(3,4),(4,2),(4,5)])
 for u,v in g.edges:g[u][v]['d']=float(rng.random())
 es=list(g.edges); blocks=[g.subgraph(b) for b in nx.biconnected_components(g)]
 base=0; gains=[]
 for b in blocks:
  ds=[a['d'] for _,_,a in b.edges(data=True)]
  if len(ds)==1:base+=ds[0]
  else:
   path=sum(ds)-max(ds);base+=path;gains.append(max(0,path-sum(ds)/2))
 for k in range(3):
  best=np.inf
  for subset in it.combinations(es,5+k):
   h=nx.Graph();h.add_nodes_from(g);h.add_edges_from((u,v,g[u][v]) for u,v in subset)
   if nx.is_connected(h):best=min(best,lp(h))
  errs.append(abs(best-(base-sum(sorted(gains,reverse=True)[:k]))))
print('selection',len(errs),max(errs))
