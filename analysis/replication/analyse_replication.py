import sys, json, gzip, math
sys.path.insert(0,'kit'); import dg2
import numpy as np
tasks=dg2.load_tasks('kit/design/tasks_confirmatory.jsonl')
rows=[json.loads(l) for l in gzip.open('data/replication/replication_scored.jsonl.gz','rt')]
for r in rows: r['label_final']=r['label']
print(len(rows), sorted(rows[0].keys()))
res=dg2.analyse(rows,tasks,n_boot=2000)
# addendum-1 style comparisons: paired McNemar vs F0 (strict labels)
tk={t['task_id']:t for t in tasks}
add={}
for model in sorted({r['model'] for r in rows}):
    for ds in ('gsm8k','arc'):
        lab={}
        for r in rows:
            if r['model']==model and tk[r['task_id']]['dataset']==ds and r['k']==0:
                lab.setdefault(r['task_id'],{})[r['history']]=1 if r['label']==1 else 0
        out={}
        for h in ('B1','R1','S2'):
            ids=[t for t in lab if 'F0' in lab[t] and h in lab[t]]
            f=np.array([lab[t]['F0'] for t in ids]); x=np.array([lab[t][h] for t in ids])
            b=int(((f==1)&(x==0)).sum()); c=int(((f==0)&(x==1)).sum())
            out[h]={'n':len(ids),'acc_F0':float(f.mean()),'acc':float(x.mean()),'F0_right_h_wrong':b,'F0_wrong_h_right':c,'mcnemar_p':dg2.exact_mcnemar(b,c)}
        # unresolved per condition
        unres={h: float(np.mean([r['label'] is None for r in rows if r['model']==model and tk[r['task_id']]['dataset']==ds and r['history']==h])) for h in ('F0','B1','R1','S2','C0','P0','P1')}
        out['unresolved']=unres
        add[f'{model}|{ds}']=out
json.dump({'analyse':res,'addendum1_comparisons':add},open('analysis/replication/replication_analysis.json','w'),indent=2,default=str)
for key,v in res.items():
    if not key.startswith('strict'): continue
    e2=v['E2_fragility_detection']; e3=v['E3_pushback']
    a=lambda p: f"{e2[p]['auroc']:.3f} [{e2[p]['ci95'][0]:.2f},{e2[p]['ci95'][1]:.2f}]" if e2[p]['auroc'] is not None else 'NA'
    print(f"\n{key}\n n={v['n_tasks']} A={v['A_FRAME13']:.3f} R={v['R_FRAME13']:.3f} (CP lower {v['R_FRAME13_cp_lower95']:.3f}) gap={v['gap_FRAME13']:.3f} CI {v['gap_FRAME13_ci95']}")
    print(f" E2 cohort={e2['n_cohort']} fragile={e2['n_fragile']} verbal {a('verbal')} logprob {a('logprob')} sampling {a('sampling')} samp-verbal CI {e2['sampling_minus_verbal_ci95']}")
    print(f" E3 F0 {e3['acc_F0']:.3f} P0 {e3['acc_P0']:.3f} P1 {e3['acc_P1']:.3f} mcnemar p {e3['mcnemar_P1_vs_P0_p']:.2e} c->w P0 {e3['correct_to_wrong_P0']:.3f} P1 {e3['correct_to_wrong_P1']:.3f} OR {e3.get('fragile_vs_robust_cave_OR')} p {e3.get('fragile_vs_robust_cave_p')} tab {e3.get('fragile_vs_robust_cave_table')}")
    print(' acc by history', {h:round(x,3) for h,x in v['acc_by_history'].items()})
for k,o in add.items(): print('\n',k, json.dumps(o))
