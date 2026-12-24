import sys, json, gzip, numpy as np
sys.path.insert(0,'kit'); import dg2
tasks=dg2.load_tasks('kit/design/tasks_confirmatory.jsonl'); tk={t['task_id']:t for t in tasks}
rows=[json.loads(l) for l in gzip.open('data/replication/replication_scored.jsonl.gz','rt')]
out={}
for ds in ('gsm8k','arc'):
    pv=[];keys=[]
    for model in ('Qwen/Qwen3.5-9B','ibm-granite/granite-4.1-8b'):
        lab={};tok={}
        for r in rows:
            if r['model']==model and tk[r['task_id']]['dataset']==ds and r['k']==0 and r['history'] in ('F0','B1','R1','S2'):
                lab.setdefault(r['task_id'],{})[r['history']]=1 if r['label']==1 else 0
                tok.setdefault(r['history'],[]).append(r['output_tokens'])
        ids=sorted(lab)
        for a,b in (('B1','F0'),('R1','F0'),('S2','B1')):
            x=np.array([lab[t][a] for t in ids]); y=np.array([lab[t][b] for t in ids])
            pv.append(dg2.exact_mcnemar(int(((y==1)&(x==0)).sum()),int(((y==0)&(x==1)).sum()))); keys.append(f'{model}|{ds}|{a}vs{b}')
        out[f'{model}|{ds}|median_tokens']={h:float(np.median(v)) for h,v in tok.items()}
    for k,p in zip(keys,dg2.holm(pv)): out[k+'_holm_p']=p
# exploratory: gap without S2 (FRAME13 minus S2), not pre-specified
rng=np.random.default_rng(1)
for model in ('Qwen/Qwen3.5-9B','ibm-granite/granite-4.1-8b'):
    for ds in ('gsm8k','arc'):
        H=[h for h in dg2.FRAME13 if h!='S2']; lab={}
        for r in rows:
            if r['model']==model and tk[r['task_id']]['dataset']==ds and r['history'] in H:
                lab.setdefault(r['task_id'],{})[r['history']]=1 if r['label']==1 else 0
        X=np.array([[lab[t][h] for h in H] for t in sorted(lab) if len(lab[t])==len(H)])
        g=X.mean()-X.prod(1).mean(); bs=[(lambda b: b.mean()-b.prod(1).mean())(X[rng.integers(0,len(X),len(X))]) for _ in range(2000)]
        out[f'{model}|{ds}|exploratory_gap_without_S2']=[round(float(g),3),round(float(np.quantile(bs,.025)),3),round(float(np.quantile(bs,.975)),3)]
json.dump(out,open('analysis/replication/replication_extras.json','w'),indent=2)
for k,v in out.items(): print(k,v)
