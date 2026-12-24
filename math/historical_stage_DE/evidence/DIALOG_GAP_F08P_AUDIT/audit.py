import json,zipfile,glob,re,hashlib, itertools
from pathlib import Path
from fractions import Fraction
from collections import Counter
import numpy as np
from scipy.optimize import linprog
from scipy.stats import beta
base=Path('/mnt/data'); out=base/'DG_F08P'; p=next(base.glob('DIALOG_GAP_pilot-*.zip')); z=zipfile.ZipFile(p)
r=[json.loads(s) for s in z.read(next(n for n in z.namelist() if n.endswith('responses.jsonl'))).splitlines()]; tasks={t['task_hash']:t for t in json.loads(z.read(next(n for n in z.namelist() if n.endswith('tasks.json'))))}; old=[json.loads(s) for s in open(base/'dg_pilot_audit_labels.jsonl')]; assert len(r)==len(old)==800
# Explicit final-answer transcription from unresolved numeric outputs, before gold comparison. Missing conclusions remain unresolved.
manual={430:'50',437:'20',448:'47/3',456:'44',461:'11',468:'665',469:'655',470:'665',488:'90',494:'90',495:'90',502:'34',525:'101',534:'32',564:'7000',566:'70/3',606:'45',622:'132',625:'300',626:'300',644:'180',648:'260',651:'240',654:'240',662:'16',665:'49',674:'255',692:'14',732:'30',733:'30',797:'235',798:'235.00'}
for i,(x,o) in enumerate(zip(r,old)):
 assert all(x[k]==o[k] for k in ['task_hash','history','response','label']); t=tasks[x['task_hash']]; x['v1']=o['revised_label']; x['v2']=x['v1']; x['extracted']=None
 if x['v1'] is None:
  if 'arc' in x['dataset']:
   s=x['response'].removeprefix('FINAL:').strip().casefold(); opts=re.findall(r'^([A-E1-5]):\s*(.+)$',t['histories'][0][0]['content'],re.M); a=[k for k,v in opts if v.strip().casefold()==s];
   if len(a)==1:x['extracted']=a[0]; x['v2']=int(a[0]==t['gold'])
  elif i in manual:
   x['extracted']=manual[i]; x['v2']=int(Fraction(manual[i])==Fraction(str(t['gold']).replace(',','')))
# All nonempty cuts excluding virtual root 8; anchor edge (8,0).
E=list(itertools.combinations(range(8),2)); cuts=np.array([[int(((s>>u)&1)!=((s>>v)&1)) for u,v in E]+[int(s&1)] for s in range(1,256)])
def cert(d,edges):
 ix=edges+[28]; sol=linprog(np.array(d)[ix],A_ub=-cuts[:,ix],b_ub=-np.ones(255),bounds=(0,None),method='highs'); assert sol.success; return max(0,1-sol.fun)
def upper(k,n,a):return np.where(k==n,1,beta.ppf(1-a,k+1,n-k))
star=[i for i,(u,v) in enumerate(E) if u==0]; cycle=[i for i,(u,v) in enumerate(E) if v==u+1 or (u,v)==(0,7)]; graphs={'star':star,'cycle':cycle,'complete':list(range(28))}; results={}
for d in sorted(set(x['dataset'] for x in r)):
 a=[x for x in r if x['dataset']==d]; ids=sorted(set(x['task_hash'] for x in a)); g={(x['task_hash'],x['history']):x for x in a}; assert len(g)==400; res={'counts':dict(Counter(str(x['v2']) for x in a)),'modes':{}}
 for mode in ['strict','optimistic']:
  X=np.array([[int(g[t,h]['v2']==1 or (mode=='optimistic' and g[t,h]['v2'] is None)) for h in range(8)] for t in ids]); n=len(X); R=X.prod(1).mean(); k=np.array([(X[:,u]!=X[:,v]).sum() for u,v in E]+[(1-X[:,0]).sum()]); m={'A':X.mean(),'R':R,'gap':X.mean()-R,'history_accuracy':X.mean(0).tolist(),'direct_lower':float(beta.ppf(.05,int(X.prod(1).sum()),n-int(X.prod(1).sum())+1)) if R else 0,'graphs':{}}
  for name,edges in graphs.items():
   plug=cert(k/n,edges); conf=cert(upper(k,n,.05/(len(edges)+1)),edges); assert conf<=plug+1e-8 and plug<=R+1e-8
   # Planning only: fixed observed rates, rounded counts, not power guarantee.
   plan={str(N):cert(upper(np.rint(k/n*N).astype(int),N,.05/(len(edges)+1)),edges) for N in [100,250,500,1000,2000,5000,10000]}
   m['graphs'][name]={'plugin':plug,'confidence':conf,'structural_loss':R-plug,'statistical_loss':plug-conf,'planning':plan}
  res['modes'][mode]=m
 results[d]=res
# Verify all eight user histories contain the exact original question and output instruction.
checks=[]
for t in tasks.values():
 q=t['histories'][0][0]['content']; checks.append(all(any(q in msg['content'] for msg in h if msg['role']=='user') for h in t['histories']))
result={'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'results':results,'task_history_exact_containment':{'passed':sum(checks),'total':len(checks)},'remaining':[{'index':i,'dataset':x['dataset'],'truncated':x['hit_token_limit']} for i,x in enumerate(r) if x['v2'] is None]}
(out/'results.json').write_text(json.dumps(result,indent=2)); (out/'labels.jsonl').write_text('\n'.join(json.dumps(x) for x in r)); print(json.dumps(result,indent=2))
