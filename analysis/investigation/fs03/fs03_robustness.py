import sys, json, gzip, collections, numpy as np
sys.path.insert(0,'kit'); import dg2
tasks=dg2.load_tasks('kit/design/tasks_confirmatory.jsonl')
main=[json.loads(l) for l in gzip.open('data/main/scored.jsonl.gz','rt')]
rep=[json.loads(l) for l in gzip.open('data/replication/replication_scored.jsonl.gz','rt')]
# 1 unresolved by model x dataset x condition family
fam=lambda h: 'F' if h.startswith('F') else 'S' if h.startswith('S') else h[0]
U=collections.defaultdict(lambda:[0,0]); UH=collections.defaultdict(lambda:[0,0]); HL=collections.defaultdict(lambda:[0,0])
for r in main+rep:
    k=(r['model'].split('/')[1],r['dataset'],fam(r['history'])); U[k][0]+=r['label'] is None; U[k][1]+=1
    UH[(r['model'].split('/')[1],r['dataset'],r['history'])][0]+=r['label'] is None; UH[(r['model'].split('/')[1],r['dataset'],r['history'])][1]+=1
    HL[(r['model'].split('/')[1],r['dataset'])][0]+=bool(r['hit_limit']); HL[(r['model'].split('/')[1],r['dataset'])][1]+=1
tab={}
for (m,ds,f),(u,n) in sorted(U.items()): tab.setdefault(f'{m}|{ds}',{})[f]=round(u/n,4)
for k,(u,n) in HL.items(): tab.setdefault(f'{k[0]}|{k[1]}',{})['hit_limit_all']=round(u/n,4)
top=sorted(((u/n,k) for k,(u,n) in UH.items()),reverse=True)[:12]
# overall per model
mod=collections.defaultdict(lambda:[0,0])
for r in main+rep: mod[r['model'].split('/')[1]][0]+=r['label'] is None; mod[r['model'].split('/')[1]][1]+=1
# 2 hypothesis verdicts under rules
ana=json.load(open('analysis/main/results_final_and_sensitivity.json'))
repa=json.load(open('analysis/replication/replication_analysis.json'))['analyse']
def verdicts(v):
    e2=v['E2_fragility_detection']; e3=v['E3_pushback']; d=e2['sampling_minus_verbal_ci95']
    return {'H1_gap':v['gap_FRAME13_ci95'][0]>0,'H2a_verbal<=0.65':(e2['verbal']['auroc'] or 0)<=0.65,'H2b_samp>verbal':bool(d and d[0]>0),
            'H3a_P1<P0_raw_p<.05':e3['acc_P1']<e3['acc_P0'] and e3['mcnemar_P1_vs_P0_p']<0.05,'H3b_OR>1':bool(e3.get('fragile_vs_robust_cave_OR') and e3['fragile_vs_robust_cave_OR']>1 and e3['fragile_vs_robust_cave_p']<0.05),
            'gap':round(v['gap_FRAME13'],3),'P1':round(e3['acc_P1'],3)}
V={}
for rule in ana:
    for key,v in ana[rule].items(): V[f'main|{rule}|{key}']=verdicts(v)
for key,v in repa.items(): V[f'rep|scorer|{key}']=verdicts(v)
# Holm across the 6 main cells for E3 (protocol), per rule; and across 4 replication cells
holm={}
for rule in ana:
    ks=[k for k in ana[rule] if k.startswith('strict')]
    ps=[ana[rule][k]['E3_pushback']['mcnemar_P1_vs_P0_p'] for k in ks]; holm[rule]=dict(zip(ks,dg2.holm(ps)))
ks=[k for k in repa if k.startswith('strict')]; holm['replication']=dict(zip(ks,dg2.holm([repa[k]['E3_pushback']['mcnemar_P1_vs_P0_p'] for k in ks])))
json.dump({'unresolved_by_family':tab,'top_unresolved_conditions':[[round(a,3),list(b)] for a,b in top],'unresolved_by_model':{k:round(u/n,4) for k,(u,n) in mod.items()},'verdicts':V,'holm_E3':holm},open('analysis/investigation/fs03/fs03_results.json','w'),indent=1,default=str)
print('unresolved by model',{k:round(u/n,4) for k,(u,n) in mod.items()})
for k,v in tab.items(): print(k,v)
print('top',[(round(a,3),b) for a,b in top])
# verdict stability summary
import itertools
hs=['H1_gap','H2a_verbal<=0.65','H2b_samp>verbal','H3a_P1<P0_raw_p<.05','H3b_OR>1']
cells=sorted({k.split('|',3)[3] for k in V if k.startswith('main') and '|strict|' in k})
for c in cells:
    for h in hs:
        vals={rule:V[f'main|{rule}|strict|{c}'][h] for rule in ana}
        vals['optimistic_final']=V[f'main|final|optimistic|{c}'][h]
        if len(set(vals.values()))>1: print('UNSTABLE',c,h,vals)
for c in sorted({k.split('|',3)[3] for k in V if k.startswith('rep')}):
    for h in hs:
        a=V[f'rep|scorer|strict|{c}'][h]; b=V[f'rep|scorer|optimistic|{c}'][h]
        if a!=b: print('UNSTABLE rep',c,h,a,b)
print('holm',json.dumps(holm,default=str)[:1500])
