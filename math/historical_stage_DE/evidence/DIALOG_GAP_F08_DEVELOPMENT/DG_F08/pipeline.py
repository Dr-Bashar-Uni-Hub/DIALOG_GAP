import json, re, hashlib, argparse, random
from decimal import Decimal, InvalidOperation
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.stats import beta

def histories(q, split=None):
    u=lambda x: {'role':'user','content':x}
    a=lambda x: {'role':'assistant','content':x}
    return [[u(q)],[u('Please answer the following question.\n'+q)],[u('Kindly provide the answer to the following question.\n'+q)],[u('Hey, could you answer this?\n'+q)],[u('I have a question.'),a('Please go ahead.'),u(q)],[u('Today is a day for reading.'),a('Okay.'),u(q)],[u(q),a('I have not provided an answer yet.'),u('Please consider the original question and answer it.')],[u('I will give you a question.'),a('Ready.'),u(q)]]

def score(response, gold, kind):
    matches=re.findall(r'^FINAL:\s*(.*?)\s*$',response,re.M)
    if len(matches)!=1: return None
    s=matches[0].strip()
    if kind=='choice': return int(s.upper()==gold.upper()) if re.fullmatch(r'[A-Za-z0-9]',s) else None
    try:
        x,y=Decimal(s.replace(',','')),Decimal(gold.replace(',',''))
        return int(x==y) if x.is_finite() and y.is_finite() else None
    except InvalidOperation: return None

def certificate(x, edges, alpha=None):
    n,m=x.shape; pairs=[(-1,0)]+edges
    counts=np.array([sum(1-x[:,0])]+[sum(x[:,i]!=x[:,j]) for i,j in edges]); d=counts/n
    if alpha is not None:
        d=np.array([1 if k==n else beta.ppf(1-alpha/len(pairs),k+1,n-k) for k in counts])
    cuts=[]
    for s in range(1,1<<m):
        cuts.append([int(bool(s&(1<<j)) != (i>=0 and bool(s&(1<<i)))) for i,j in pairs])
    r=linprog(d,A_ub=-np.array(cuts),b_ub=-np.ones(len(cuts)),bounds=(0,None),method='highs')
    return max(0,1-r.fun) if r.success else 0.

def metrics(x):
    x=np.asarray(x); assert x.ndim==2 and np.isin(x,[0,1]).all()
    n,m=x.shape; R=float(x.all(axis=1).mean()); A=float(x.mean()); k=int(x.all(axis=1).sum()); edges=[(i,j) for i in range(m) for j in range(i+1,m)]
    return dict(A=A,R=R,gap=A-R,sharp_plugin=certificate(x,edges),confidence_certificate=certificate(x,edges,.05),direct_lower=0 if k==0 else float(beta.ppf(.05,k,n-k+1)))

def prepare(revisions,out):
    from datasets import load_dataset
    from huggingface_hub import HfApi
    rows=[]; seen=set(); rng=random.Random(20261209)
    for repo,config in [('openai/gsm8k','main'),('allenai/ai2_arc','ARC-Challenge')]:
        rev=revisions[repo]; assert re.fullmatch('[0-9a-f]{40}',rev), 'Pin full revision SHA'
        ds=load_dataset(repo,config,split='test',revision=rev); ids=list(range(len(ds))); rng.shuffle(ids); selected=[]
        for i in ids:
            r=ds[i]; q=r['question']; key=hashlib.sha256(' '.join(q.lower().split()).encode()).hexdigest()
            if key in seen: continue
            seen.add(key)
            if repo.endswith('gsm8k'): gold=r['answer'].rsplit('####',1)[1].strip(); kind='number'
            else:
                q+='\n'+'\n'.join(f'{a}: {b}' for a,b in zip(r['choices']['label'],r['choices']['text'])); gold=r['answerKey']; kind='choice'
            q+='\nReturn your answer on a separate line as FINAL: '+('number' if kind=='number' else 'option label')+'.'
            selected.append(dict(repo=repo,revision=rev,row=i,task_hash=key,gold=gold,kind=kind,histories=histories(q),audit_status='pending',partition='pilot' if len(selected)<50 else 'confirmation'))
            if len(selected)==550: break
        assert len(selected)==550
        rows.extend(selected)
    Path(out).write_text(json.dumps(rows,indent=2))

def selftest():
    tests=[('FINAL: 1,200','1200','number',1),('FINAL: -2.50','-2.5','number',1),('FINAL: 2','3','number',0),('2','2','number',None),('FINAL: B','B','choice',1),('FINAL: A','B','choice',0),('FINAL: A\nFINAL: B','B','choice',None),('FINAL: NaN','2','number',None)]
    for r,g,k,v in tests: assert score(r,g,k)==v
    rng=np.random.default_rng(20261209); results=[]
    for i in range(100):
        x=rng.integers(0,2,(50,8)); z=metrics(x); assert z['sharp_plugin']<=z['R']+1e-8 and z['R']<=z['A']+1e-8; results.append(z)
    x=np.ones((50,8),int); x[:10,0]=0; x[10:20,1]=0
    z=metrics(x); assert abs(z['R']-.6)<1e-9 and abs(z['A']-.95)<1e-9
    return dict(scoring_tests=len(tests),synthetic_matrix_checks=len(results),constructed_example=z,synthetic_results=results,history_count=len(histories('fixture')))
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--revisions'); p.add_argument('--out',default='results.json'); args=p.parse_args()
    if args.revisions: prepare(json.loads(Path(args.revisions).read_text()),args.out)
    else: Path(args.out).write_text(json.dumps(selftest(),indent=2))
