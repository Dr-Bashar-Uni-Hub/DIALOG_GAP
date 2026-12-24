# FS01: Mathematical originality (24 December 2026)

**Decision: NO GO for any original theorem. LIMITED GO for one classical, sharp bound used as an empirical illustration, clearly credited.**

## 1. What was re-examined
Stage D/E inventory T1–T12 (docs/STAGE_E_FREEZE.md, docs/CLAIM_REGISTER.md), the replay report (verification/replay/replay_report.json), and the negative findings F08P, F09/14 and F15.

## 2. Claim-by-claim assessment
| ID | Result | Nearest established result | Correctness | Originality | Relevance to DG2 |
|---|---|---|---|---|---|
| T1 | Single-anchor cut-cover lower bound on R from pairwise disagreement upper bounds | LP duality over the cut cone (Deza and Laurent 1997). The optimal cover value equals half the Held–Karp subtour-LP value. Re-checked today: max abs difference 0 over 60 random instances (chk/hk.py). Same family as Hunter (1976) and Hailperin (1965) bounds. | Replayed (360 LP checks, error 3e-16) | Known; at most a variant | None: DG2 observes full per-task label vectors, so R is measured directly |
| T2 | Polynomial separation by min cut | Standard separation for cut constraints (Grötschel, Lovász and Schrijver) | Correct | Known | None |
| T3 | Selection objective monotone, not submodular | Three-vertex counterexample | Correct | Trivial example | None |
| T4 | NP-hard budgeted pair selection (Hamiltonian-cycle reduction) | Graph-based union-bound complexity (Scozzari and Tardella 2018; Kaski, Mannila and Mohapatra, ESA 2026) | Proof sketch correct; not externally audited | Plausible variant of known hardness | None in practice |
| T5–T7 | Block additivity, cycle formula, linear-time cactus certificate | Decomposition of cut/subtour LPs on 2-connected blocks and cacti | Code preserved; some reruns pending | Variants of standard decompositions | None |
| T8–T9 | Cactus selection, integer costs by multiple-choice knapsack DP | Textbook MCKP dynamic programming | Replayed (300 cases, error 0) | Known technique | None |
| T10 | Virtual always-correct anchor | Standard reduction | Correct | Known | None |
| T11 | Unconstrained unobserved history gives zero guarantee | Immediate | Correct | Trivial | Used only as a remark |
| T12 | Allocation n ∝ (a/c)^(2/3) | Lagrangian / Neyman-type allocation | Replayed (500 cases) | Known technique | None |

**Empirical record.** On real pilot data the certificates were structurally zero (F08P star/cycle/complete; F09/14 200 splits and 500 resamples; F15 cost allocation). Direct estimation from paired labels dominated in every case.

## 3. New check on DG2 data (pairwise_lp_results.json)
For each of the 10 cells, using strict scorer labels:
- **Marginals only.** The best lower bound on R from the 13 per-framing accuracies is the Fréchet–Bonferroni bound max(0, 1 − Σ(1 − A_h)). This bound is sharp for marginal information.
- **All pairwise joint rates.** We also computed the exact interval (Hailperin atom LP over 2^13 patterns, HiGHS) given all 13 marginals and 78 pairwise joint-correct rates.

| Cell | True R | Marginal-only lower bound | Pairwise-LP interval |
|---|---|---|---|
| Qwen2.5 ARC | 0.828 | 0 | [0.812, 0.848] |
| Qwen2.5 GSM8K | 0.244 | 0 | [0.152, 0.258] |
| Llama ARC | 0.752 | 0 | [0.710, 0.782] |
| Llama GSM8K | 0.502 | 0 | [0.288, 0.594] |
| Mistral ARC | 0.652 | 0 | [0.559, 0.706] |
| Mistral GSM8K | 0.030 | 0 | [0.000, 0.042] |
| Qwen3.5 ARC | 0.908 | 0.502 | [0.874, 0.932] |
| Qwen3.5 GSM8K | 0.282 | 0 | [0.262, 0.304] |
| Granite ARC | 0.836 | 0 | [0.761, 0.876] |
| Granite GSM8K | 0.884 | 0.134 | [0.858, 0.908] |

**Reading.**
- *Per-framing accuracy cannot certify reliability.* The kind of table a multi-prompt evaluation reports gives a vacuous lower bound (0) in 8 of 10 cells, even where accuracy under every framing exceeds 0.87.
- *Pairwise joint rates narrow the interval considerably but do not identify R.* Interval widths are 0.04–0.31. Computing them needs every pair observed on the same tasks, at which point R itself is observed. They therefore offer no saving.

Both bounds are classical (Fréchet; Boole–Bonferroni; Hailperin 1965). Only the empirical observation is new.

## 4. Decision
- **No original theorem** in T1–T12 meets the bar of originality, correctness and practical relevance for DG2. None enters the manuscript as a contribution.
- **LIMITED GO:** one short paragraph, plus a supplementary table, stating the sharp marginal-only bound and its vacuity in 8 of 10 cells. It is credited as classical and motivates measuring R from joint per-task labels. This sharpens the originality argument relative to multi-prompt evaluation, which reports per-prompt distributions, not the joint conjunction.
