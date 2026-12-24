"""Figures for the DG2 manuscript. Reads archived analysis JSON only. Writes PNG (600 dpi) and PDF."""
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
GREY, BLUE, LIGHT = "#9a9a9a", "#1f5fbf", "#cfcfcf"
main = json.load(open("analysis/main/results_final_and_sensitivity.json"))["final"]
rep = json.load(open("analysis/replication/replication_analysis.json"))
fs02 = json.load(open("analysis/investigation/fs02/fs02_results.json"))
short = {"Qwen/Qwen2.5-7B-Instruct": "Qwen2.5-7B (2024)", "meta-llama/Llama-3.1-8B-Instruct": "Llama-3.1-8B (2024)",
         "mistralai/Mistral-7B-Instruct-v0.3": "Mistral-7B (2024)", "Qwen/Qwen3.5-9B": "Qwen3.5-9B (2026)", "ibm-granite/granite-4.1-8b": "Granite-4.1-8B (2026)"}
def cells():
    out = []
    for src in (main, rep["analyse"]):
        for k, v in src.items():
            if not k.startswith("strict"): continue
            _, m, ds = k.split("|")
            out.append(dict(m=short[m], ds="GSM8K" if ds == "gsm8k" else "ARC-Challenge", A=v["A_FRAME13"], R=v["R_FRAME13"],
                            lo=v["gap_FRAME13_ci95"][0], hi=v["gap_FRAME13_ci95"][1], worst=min(v["acc_by_history"].values())))
    return out
# Figure 1: A, worst-framing accuracy and R per cell
C = cells()
fig, axes = plt.subplots(2, 1, figsize=(6.3, 5.2), sharex=True)
for ax, ds in zip(axes, ("GSM8K", "ARC-Challenge")):
    rows = sorted([c for c in C if c["ds"] == ds], key=lambda c: c["A"] - c["R"])
    for i, c in enumerate(rows):
        ax.plot([c["R"], c["A"]], [i, i], color=LIGHT, lw=3, zorder=1)
        ax.scatter(c["A"], i, color=GREY, s=36, zorder=3, label="Mean accuracy A" if i == 0 else None)
        ax.scatter(c["worst"], i, marker="|", color="black", s=90, zorder=4, label="Worst-framing accuracy" if i == 0 else None)
        ax.scatter(c["R"], i, color=BLUE, s=36, zorder=3, label="All-history reliability R" if i == 0 else None)
        ax.text(1.02, i, f"{c['A']-c['R']:.2f}", va="center", fontsize=8, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([c["m"] for c in rows]); ax.set_title(ds, loc="left", fontsize=9, fontweight="bold")
    ax.set_xlim(0, 1); ax.grid(axis="x", color="#eeeeee")
    ax.text(1.02, len(rows) - 0.4, "Gap", fontsize=8, transform=ax.get_yaxis_transform(), color="#555555")
axes[1].set_xlabel("Share of 500 tasks")
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=3, fontsize=7.5, frameon=False)
fig.suptitle("Fig. 1  Mean accuracy, worst-framing accuracy and all-history reliability", x=0.01, ha="left", fontsize=10)
fig.tight_layout(rect=(0, 0, 0.95, 0.91)); fig.savefig("figures/Fig1_accuracy_vs_reliability.png", dpi=600); fig.savefig("figures/Fig1_accuracy_vs_reliability.pdf"); plt.close(fig)
# Figure 2: brevity factorial on GSM8K (accuracy and median tokens)
fact = [("Qwen2.5-7B (2024)", [0.874, 0.324, 0.814, 0.272], [199, 6, 185, 6]),
        ("Llama-3.1-8B (2024)", [0.844, 0.800, 0.832, 0.646], [136, 88, 137, 72]),
        ("Mistral-7B (2024)", [0.126, 0.076, 0.090, 0.078], [96, 14, 102, 11])]
ex = rep["addendum1_comparisons"]; ext = json.load(open("analysis/replication/replication_extras.json"))
for mid, name in (("Qwen/Qwen3.5-9B", "Qwen3.5-9B (2026)"), ("ibm-granite/granite-4.1-8b", "Granite-4.1-8B (2026)")):
    e = ex[f"{mid}|gsm8k"]; t = ext[f"{mid}|gsm8k|median_tokens"]
    fact.append((name, [e["B1"]["acc_F0"], e["B1"]["acc"], e["R1"]["acc"], e["S2"]["acc"]], [t["F0"], t["B1"], t["R1"], t["S2"]]))
conds = ["F0 neutral", "B1 brief", "R1 rude", "S2 rude + brief"]; shades = ["#5b5b5b", BLUE, "#b0b0b0", "#7fa3df"]
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw={"width_ratios": [1.15, 1]})
x = np.arange(len(fact)); w = 0.2
for j, cnd in enumerate(conds):
    axes[0].bar(x + (j - 1.5) * w, [f[1][j] for f in fact], w, color=shades[j], label=cnd)
    axes[1].bar(x + (j - 1.5) * w, [f[2][j] for f in fact], w, color=shades[j])
for ax, lab in zip(axes, ("GSM8K accuracy", "Median output tokens")):
    ax.set_xticks(x); ax.set_xticklabels([f[0].split("-")[0].replace("Llama","Llama-3.1").replace("Qwen2.5","Qwen2.5").replace("Granite","Granite-4.1") + "\n" + f[0].split("(")[1].rstrip(")") for f in fact], fontsize=7); ax.set_ylabel(lab)
axes[0].set_ylim(0, 1); fig.legend(*axes[0].get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.01, 0.93), ncol=4, fontsize=7.5, frameon=False)
fig.suptitle("Fig. 2  Brevity, not rudeness: accuracy and output length on GSM8K", x=0.01, ha="left", fontsize=10)
fig.tight_layout(rect=(0, 0, 1, 0.86)); fig.savefig("figures/Fig2_brevity_factorial.png", dpi=600); fig.savefig("figures/Fig2_brevity_factorial.pdf"); plt.close(fig)
# Figure 3: budgeted audits, recall vs budget
ks = list(range(1, 13)); L = fs02["lomo"]
def series(key):
    v = np.array([[L[c][str(k)][key] for c in L] for k in ks]); return np.median(v, 1), v.min(1), v.max(1)
fig, ax = plt.subplots(figsize=(5.2, 3.2))
for key, col, lab in (("random_recall", GREY, "Random subsets"), ("ranked_recall", "#6f6f6f", "Accuracy-ranked"), ("greedy_recall", BLUE, "Greedy coverage")):
    med, lo, hi = series(key)
    ax.plot([k + 1 for k in ks], med, color=col, lw=2 if key == "greedy_recall" else 1.3, label=lab, ls="--" if key == "ranked_recall" else "-")
    if key == "greedy_recall": ax.fill_between([k + 1 for k in ks], lo, hi, color=col, alpha=0.12, lw=0)
ax.set_xlabel("Generations per task (F0 + k framings)"); ax.set_ylabel("Fragile answers caught (median, range)")
ax.set_xticks(range(2, 14)); ax.set_ylim(0, 1.02); ax.axvline(5, color="#dddddd", lw=1); ax.text(5.15, 0.05, "5 of 13", fontsize=7, color="#666666")
ax.legend(fontsize=7.5, frameon=False, loc="lower right")
ax.set_title("Fig. 3  Budgeted audits: framings chosen on other models", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig("figures/Fig3_budgeted_audits.png", dpi=600); fig.savefig("figures/Fig3_budgeted_audits.pdf"); plt.close(fig)
print("ok")
