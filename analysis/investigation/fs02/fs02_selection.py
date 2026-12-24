import sys, json, gzip, itertools, numpy as np
sys.path.insert(0,'kit'); import dg2
H=dg2.FRAME13; O=H[1:]; rng=np.random.default_rng(20261224)
def load(path):
    lab={}; tok={}
    for l in gzip.open(path,'rt'):
        r=json.loads(l)
        if r['history'] in H and r['k']==0:
            key=(r['model'],r['dataset'])
            lab.setdefault(key,{}).setdefault(r['task_id'],{})[r['history']]=1 if r['label']==1 else 0
            tok.setdefault(key,{}).setdefault(r['history'],[]).append(r['output_tokens'] or 0)
    return lab,tok
L1,T1=load('data/main/scored.jsonl.gz'); L2,T2=load('data/replication/replication_scored.jsonl.gz')
LAB={**L1,**L2}; TOK={**T1,**T2}
cells={}
for key,d in LAB.items():
    ids=sorted(t for t in d if len(d[t])==13)
    X=np.array([[d[t][h] for h in H] for t in ids],dtype=np.int8)
    cells[key]={'X':X,'tok':np.array([np.mean(TOK[key][h]) for h in H])}
def fragile_mask(X): return (X[:,0]==1)&(X.prod(1)==0)
def caught(X,S):  # S = indices into H (excluding 0); fragile caught if any selected framing wrong
    return (X[:,S]==0).any(1) if len(S) else np.zeros(len(X),bool)
def recall(X,S):
    f=fragile_mask(X); return float(caught(X,S)[f].mean()) if f.any() else np.nan
def rs(X,S): return float(X[:,[0]+list(S)].prod(1).mean())
def sel_ranked(Xtr,k): return list(np.argsort(Xtr[:,1:].mean(0),kind='stable')[:k]+1)
def sel_greedy(Xtr,k,cost=None):
    f=fragile_mask(Xtr); S=[]; cov=np.zeros(len(Xtr),bool)
    for _ in range(k):
        best=None;bv=-1
        for j in range(1,13):
            if j in S: continue
            gain=((Xtr[:,j]==0)&f&~cov).sum()
            v=gain/(cost[j] if cost is not None else 1)
            if v>bv: bv=v;best=j
        S.append(best); cov|=(Xtr[:,best]==0)
    return S
def random_mean(X,k,fn):
    vals=[fn(X,list(S)) for S in itertools.combinations(range(1,13),k)]; return float(np.mean(vals))
def oracle(X,k): return max(recall(X,list(S)) for S in itertools.combinations(range(1,13),k))
def boot_diff(X,S1,S2,B=1000):
    f=np.where(fragile_mask(X))[0]; c1=caught(X,S1)[f].astype(float); c2=caught(X,S2)[f].astype(float)
    if len(f)==0: return [np.nan,np.nan]
    d=[(c1[i]-c2[i]).mean() for i in (rng.integers(0,len(f),len(f)) for _ in range(B))]
    return [float(np.quantile(d,.025)),float(np.quantile(d,.975))]
def boot_vs_random(X,S,k,B=1000):
    f=np.where(fragile_mask(X))[0]
    if len(f)==0: return [np.nan,np.nan]
    c=caught(X,S)[f].astype(float); subs=list(itertools.combinations(range(1,13),k))
    cr=np.mean([caught(X,list(s))[f] for s in subs],axis=0)  # per-task expected catch under random subset
    d=[(c[i]-cr[i]).mean() for i in (rng.integers(0,len(f),len(f)) for _ in range(B))]
    return [float(np.quantile(d,.025)),float(np.quantile(d,.975))]
def tokcost(key,S): t=cells[key]['tok']; return float(t[0]+t[list(S)].sum()) if S else float(t[0])
out={'lomo':{},'cv':{},'adaptive':{},'equal_budget':{},'selected_lomo':{}}
models=sorted({k[0] for k in cells}); dsets=sorted({k[1] for k in cells})
for ds in dsets:
    for m in models:
        key=(m,ds); X=cells[key]['X']; R=float(X.prod(1).mean())
        Xtr=np.vstack([cells[(mm,ds)]['X'] for mm in models if mm!=m])
        ctr=np.mean([cells[(mm,ds)]['tok'] for mm in models if mm!=m],axis=0)
        row={'R':R,'n_fragile':int(fragile_mask(X).sum())}
        for k in range(1,13):
            g=sel_greedy(Xtr,k); rk=sel_ranked(Xtr,k); gc=sel_greedy(Xtr,k,ctr)
            row[k]={'random_recall':random_mean(X,k,recall),'ranked_recall':recall(X,rk),'greedy_recall':recall(X,g),'costgreedy_recall':recall(X,gc),
                    'oracle_recall':oracle(X,k) if k<=6 or k>=10 else None,
                    'random_Rs_err':random_mean(X,k,rs)-R,'greedy_Rs_err':rs(X,g)-R,'ranked_Rs_err':rs(X,rk)-R,
                    'gens':1+k,'tok_greedy':tokcost(key,g),'tok_costgreedy':tokcost(key,gc),'tok_all13':tokcost(key,list(range(1,13)))}
            if k in (2,4):
                row[k]['ci_greedy_minus_random']=boot_vs_random(X,g,k); row[k]['ci_greedy_minus_ranked']=boot_diff(X,g,rk)
                out['selected_lomo'][f'{m}|{ds}|k{k}']=[H[j] for j in g]
        out['lomo'][f'{m}|{ds}']=row
        # 5-fold CV within cell
        idx=rng.permutation(len(X)); folds=np.array_split(idx,5); cv={}
        for k in (2,4):
            acc={'random':[],'ranked':[],'greedy':[]}
            for f in folds:
                tr=np.setdiff1d(idx,f); Xa,Xb=X[tr],X[f]
                acc['greedy'].append(caught(Xb,sel_greedy(Xa,k))[fragile_mask(Xb)].sum()); acc['ranked'].append(caught(Xb,sel_ranked(Xa,k))[fragile_mask(Xb)].sum())
                acc['random'].append(np.mean([caught(Xb,list(s))[fragile_mask(Xb)].sum() for s in itertools.combinations(range(1,13),k)]))
            nf=fragile_mask(X).sum(); cv[k]={a:float(sum(v)/nf) if nf else None for a,v in acc.items()}
        out['cv'][f'{m}|{ds}']=cv
        # adaptive stop-at-first-failure, order by training failure rate per token
        fr=1-Xtr.mean(0); order=[0]+sorted(range(1,13),key=lambda j:-(fr[j]/max(ctr[j],1)))
        gens=[]; toks=[]; t=cells[key]['tok']
        for x in X:
            n=0; tk=0
            for j in order:
                n+=1; tk+=t[j]
                if x[j]==0: break
            gens.append(n); toks.append(tk)
        out['adaptive'][f'{m}|{ds}']={'mean_gens':float(np.mean(gens)),'mean_tokens':float(np.mean(toks)),'all13_tokens':float(t.sum()),'order':[H[j] for j in order]}
        # equal-budget comparison
        eb={}
        for G in (3,5):
            S=sel_greedy(Xtr,G-1); errB=abs(rs(X,S)-R)
            m_t=int(round(len(X)*G/13)); sims=[abs(X[rng.choice(len(X),m_t,replace=False)].prod(1).mean()-R) for _ in range(2000)]
            eb[G]={'B_subset_abs_err':errB,'A_tasksample_mean_abs_err':float(np.mean(sims)),'A_tasks':m_t}
        out['equal_budget'][f'{m}|{ds}']=eb
        print(m,ds,'R=%.3f nfrag=%d'%(R,row['n_fragile']), 'k2 rec rand/rank/greedy/oracle %.2f/%.2f/%.2f/%.2f'%(row[2]['random_recall'],row[2]['ranked_recall'],row[2]['greedy_recall'],row[2]['oracle_recall']),'k4 %.2f/%.2f/%.2f/%.2f'%(row[4]['random_recall'],row[4]['ranked_recall'],row[4]['greedy_recall'],row[4]['oracle_recall']), 'CI g-r k2',[round(x,2) for x in row[2]['ci_greedy_minus_random']], 'adaptive gens %.2f'%out['adaptive'][f'{m}|{ds}']['mean_gens'], 'EB',{G:(round(v['B_subset_abs_err'],3),round(v['A_tasksample_mean_abs_err'],3)) for G,v in eb.items()},flush=True)
json.dump(out,open('analysis/investigation/fs02/fs02_results.json','w'),indent=1,default=float)
