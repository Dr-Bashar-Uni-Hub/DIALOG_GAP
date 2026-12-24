import sys, json, gzip, pandas as pd
sys.path.insert(0,'kit'); import dg2
tasks=dg2.load_tasks('kit/design/tasks_confirmatory.jsonl')
base=[json.loads(l) for l in gzip.open('data/main/scored.jsonl.gz','rt')]
K=pd.read_csv('annotation/ai_judges/merged_labels.csv',dtype=str,keep_default_na=False)
M={'correct':1,'incorrect':0,'no_answer':None}
def run(name, col):
    S=[dict(r) for r in base]
    for r in S: r['label_final']=r['label']
    if col:
        for _,k in K.iterrows(): S[int(k.row)]['label_final']=M[k[col]]
    res=dg2.analyse(S,tasks,n_boot=500)
    out={}
    for key,v in res.items():
        mode,model,ds=key.split('|')
        if mode!='strict': continue
        e2=v['E2_fragility_detection']; e3=v.get('E3_pushback',{})
        out[(model.split('/')[1][:10],ds)]=(round(v['gap_FRAME13'],3), e2['verbal']['auroc'] and round(e2['verbal']['auroc'],2),
             e2['sampling']['auroc'] and round(e2['sampling']['auroc'],2), round(e3.get('acc_P0',0),3), round(e3.get('acc_P1',0),3),
             e3.get('fragile_vs_robust_cave_OR') and round(e3['fragile_vs_robust_cave_OR'],1))
    return out
R={n:run(n,c) for n,c in (('scorer','') ,('gemini','gem'),('chatgpt','gpt'))}
print('cell | gap, verbalAUROC, samplingAUROC, accP0, accP1, caveOR   [scorer / gemini / chatgpt]')
for cell in R['scorer']:
    print(cell); [print('   ',n,R[n][cell]) for n in R]
