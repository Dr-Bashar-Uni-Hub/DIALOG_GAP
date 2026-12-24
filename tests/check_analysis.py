import json, gzip, sys, numpy as np, pandas as pd
from scipy.stats import mannwhitneyu
sys.path.insert(0, "/tmp/dg2root/DG2_kit"); import dg2
root = "/tmp/dg2root/analysis"
s = pd.DataFrame([json.loads(l) for l in gzip.open(f"{root}/scored.jsonl.gz", "rt")])
res = json.load(open(f"{root}/results_auto_only.json"))
m, ds = "fake/model-two", "gsm8k"
c = s[(s.model == m) & (s.dataset == ds)]
lab = c.pivot_table(index="task_id", columns="history", values="label", aggfunc="first").fillna(0)
X = lab[dg2.FRAME13]
A, R = X.values.mean(), X.prod(1).mean()
r = res[f"strict|{m}|{ds}"]
print("A", A, r["A_FRAME13"], "| R", R, r["R_FRAME13"])
coh = X.index[X["F0"] == 1]; robust = X.loc[coh].prod(1) == 1
conf = c[c.history == "C0"].set_index("task_id")["confidence"].reindex(coh)
ok = conf.notna()
u = mannwhitneyu(conf[ok & robust], conf[ok & ~robust]).statistic
print("verbal AUROC", u / ((ok & robust).sum() * (ok & ~robust).sum()), r["E2_fragility_detection"]["verbal"]["auroc"])
