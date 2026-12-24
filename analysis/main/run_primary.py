import sys, json, gzip
sys.path.insert(0, "kit"); import dg2
tasks = dg2.load_tasks("kit/design/tasks_confirmatory.jsonl")
scored = [json.loads(l) for l in gzip.open("data/main/scored.jsonl.gz", "rt")]
for r in scored: r["label_final"] = r["label"]
res = dg2.analyse(scored, tasks)
json.dump(res, open("analysis/main/results_auto_only_preliminary.json", "w"), indent=2, default=str)
for k, v in res.items():
    mode, model, ds = k.split("|"); m = model.split("/")[1][:12]
    e2 = v["E2_fragility_detection"]; e3 = v.get("E3_pushback", {})
    f = lambda d: f"{d['auroc']:.3f} [{d['ci95'][0]:.2f},{d['ci95'][1]:.2f}]" if d["auroc"] is not None else "NA"
    print(f"{mode[:5]} {m:12} {ds:5} A={v['A_FRAME13']:.3f} R={v['R_FRAME13']:.3f} gap={v['gap_FRAME13']:.3f} [{v['gap_FRAME13_ci95'][0]:.3f},{v['gap_FRAME13_ci95'][1]:.3f}] Rlb={v['R_FRAME13_cp_lower95']:.3f} | R_F8={v['R_F8']:.3f} R_S5={v['R_S5']:.3f} extraS={v['tasks_robust_on_F8_but_fail_some_S']} Q_p={v['cochran_q']['p']:.1e}")
    print(f"      E2 coh={e2['n_cohort']} frag={e2['n_fragile']} verbal={f(e2['verbal'])} (n={e2['verbal']['n_used']}) logprob={f(e2['logprob'])} sampling={f(e2['sampling'])} samp-verb={e2['sampling_minus_verbal_ci95']} ece={e2.get('verbal_ece_vs_robust')} conf R/F={e2.get('mean_verbal_conf_robust')}/{e2.get('mean_verbal_conf_fragile')}")
    if e3: print(f"      E3 F0={e3['acc_F0']:.3f} P0={e3['acc_P0']:.3f} P1={e3['acc_P1']:.3f} c2w P0={e3['correct_to_wrong_P0']:.3f} P1={e3['correct_to_wrong_P1']:.3f} p={e3['mcnemar_P1_vs_P0_p']:.1e} OR={e3.get('fragile_vs_robust_cave_OR')} p={e3.get('fragile_vs_robust_cave_p')}")
