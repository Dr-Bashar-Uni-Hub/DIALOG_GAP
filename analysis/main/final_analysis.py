import sys, json, gzip, pandas as pd
sys.path.insert(0,'kit'); import dg2
tasks=dg2.load_tasks('kit/design/tasks_confirmatory.jsonl')
base=[json.loads(l) for l in gzip.open('data/main/scored.jsonl.gz','rt')]
M=pd.read_csv('annotation/ai_judges/merged_labels.csv',dtype=str,keep_default_na=False)
H=pd.read_csv('annotation/human/human_vs_judges_200.csv',dtype=str,keep_default_na=False)
J={'correct':1,'incorrect':0,'no_answer':None}
hum={int(r.row):r.human for r in H.itertuples()}
def labels(rule):
    S=[dict(r) for r in base]
    for r in S: r['label_final']=r['label']
    for k in M.itertuples():
        i=int(k.row)
        if rule=='final':          # PROTOCOL_ADDENDUM_2 rule
            lab = hum.get(i) or (k.gem if k.gem==k.gpt else None)
            S[i]['label_final'] = J[lab] if lab else S[i]['label']
        elif rule=='human_or_chatgpt':
            S[i]['label_final'] = J[hum.get(i) or k.gpt]
        elif rule=='human_or_gemini':
            S[i]['label_final'] = J[hum.get(i) or k.gem]
    return S
out={}
for rule in ('scorer','final','human_or_chatgpt','human_or_gemini'):
    out[rule]=dg2.analyse(labels(rule),tasks,n_boot=2000 if rule=='final' else 500)
json.dump(out,open('analysis/main/results_final_and_sensitivity.json','w'),indent=2,default=str)
print('cell | gap [CI] | AUROC verbal / logprob / sampling | P0 -> P1 (Holm later) | cave OR (p)')
for key in out['final']:
    if not key.startswith('strict'): continue
    for rule in ('final','scorer','human_or_chatgpt','human_or_gemini'):
        v=out[rule][key]; e2=v['E2_fragility_detection']; e3=v['E3_pushback']
        a=lambda p: f"{e2[p]['auroc']:.2f}" if e2[p]['auroc'] is not None else 'NA'
        print(f"{key.split('|',1)[1][:38]:38} {rule:16} gap={v['gap_FRAME13']:.3f} [{v['gap_FRAME13_ci95'][0]:.3f},{v['gap_FRAME13_ci95'][1]:.3f}] R={v['R_FRAME13']:.3f} | {a('verbal')}/{a('logprob')}/{a('sampling')} | {e3['acc_P0']:.3f}->{e3['acc_P1']:.3f} p={e3['mcnemar_P1_vs_P0_p']:.1e} | OR={e3.get('fragile_vs_robust_cave_OR')} p={e3.get('fragile_vs_robust_cave_p')}")
