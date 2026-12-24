# FS02: Condition selection on the existing archive (24 December 2026)

**Decision: NO GO for an original algorithm. LIMITED GO for a budgeted-audit result, reported as supplementary practical guidance and credited as standard greedy coverage.**

Plan written before the run: `FS02_PLAN.md`. Code: `fs02_selection.py`. Output: `fs02_results.json`. Data: strict scorer labels, 10 cells, no new generations.

## 1. Setup
- **Fixed part.** F0, the benchmark prompt, is always run.
- **Selection.** A method picks k of the 12 other framings, using data from the other four models on the same dataset (leave-one-model-out, the primary protocol), or from other tasks of the same model (5-fold CV, the secondary protocol).
- **Detection target.** A fragile answer is one correct at F0 but wrong under at least one of the 13 framings. Recall@k is the share of fragile answers caught by F0 plus the k chosen framings.
- **Bound target.** R_S, the share correct under F0 + S, is always an upper bound on R.

## 2. Methods
| Method | Description |
|---|---|
| Random | Exact mean over all C(12, k) subsets |
| Accuracy-ranked | The k framings with the lowest accuracy on training data |
| Greedy coverage | Adds the framing that catches the most uncaught fragile training answers. Standard maximum-coverage greedy, (1 − 1/e)-approximate on training data. |
| Cost-aware greedy | Coverage per output token |
| Oracle | Best subset chosen on the test data itself (a ceiling, not a method) |
| Adaptive stop-at-first-failure | Per task, run framings in order of training failure rate per token and stop at the first failure. Classical series-system testing. Gives R exactly. |
| Stage D/E certificate-driven selection | **Excluded:** with any framing unobserved, its guarantee over all 13 is 0 (T11), so it cannot serve this purpose |

## 3. Results (leave-one-model-out)
| Cell | Fragile answers | Recall@2: random / greedy / oracle | Recall@4: random / greedy / oracle | Greedy − random at k = 2 [95% CI] | R_S − R at k = 4 | Adaptive: mean generations of 13 |
|---|---|---|---|---|---|---|
| Qwen2.5 GSM8K | 315 | 0.24 / 0.98 / 0.99 | 0.42 / 0.98 / 0.99 | [0.72, 0.77] | 0.010 | 4.7 |
| Qwen3.5 GSM8K | 325 | 0.19 / 0.96 / 0.97 | 0.37 / 0.97 / 0.99 | [0.74, 0.79] | 0.020 | 5.2 |
| Llama GSM8K | 171 | 0.33 / 0.73 / 0.79 | 0.52 / 0.86 / 0.90 | [0.33, 0.48] | 0.048 | 7.9 |
| Granite GSM8K | 25 | 0.49 / 0.44 / 0.68 | 0.71 / 0.64 / 0.92 | [−0.20, 0.11] | 0.018 | 11.8 |
| Mistral GSM8K | 48 | 0.72 / 0.73 / 0.92 | 0.86 / 0.83 / 1.00 | [−0.08, 0.08] | 0.016 | 1.6 |
| Qwen2.5 ARC | 22 | 0.40 / 0.64 / 0.68 | 0.61 / 0.91 / 0.91 | [0.05, 0.41] | 0.004 | 11.2 |
| Qwen3.5 ARC | 24 | 0.37 / 0.33 / 0.62 | 0.57 / 0.71 / 0.83 | [−0.19, 0.13] | 0.014 | 12.1 |
| Llama ARC | 44 | 0.43 / 0.70 / 0.70 | 0.62 / 0.93 / 0.93 | [0.15, 0.41] | 0.006 | 10.5 |
| Mistral ARC | 54 | 0.38 / 0.41 / 0.59 | 0.57 / 0.76 / 0.81 | [−0.07, 0.14] | 0.026 | 9.5 |
| Granite ARC | 43 | 0.52 / 0.67 / 0.72 | 0.73 / 0.88 / 0.91 | [0.02, 0.28] | 0.010 | 11.4 |

**Framings chosen.**
- GSM8K: S2 first in every case, then usually S1 (Llama: F6).
- ARC: S3 then S2 (Qwen3.5: S3, S5). F6 and S5 follow at k = 4.

## 4. Findings
1. **The pre-specified criterion was met, narrowly.** Greedy beats random by at least 0.10, with the CI excluding 0, at k = 2 in 6 of 10 cells (threshold 6).
2. **Greedy is no better than accuracy ranking.** The greedy − ranked CI includes 0 in every cell. Choosing the framings that were hardest for other models is as good as the coverage optimiser.
3. **One framing does most of the work.** The brevity-carrying S2 alone catches 95–98% of fragile GSM8K answers in both Qwen models. Where failures are shared across models, transfer works. Where they are diffuse and model-specific (Granite GSM8K, Qwen3.5 ARC, Mistral), selected subsets do no better than random, and the oracle shows a large unexploited gap.
4. **A budgeted audit is useful for detection.** F0 plus 4 framings (5 of 13 generations, 38% of the budget) catches 64–98% of fragile answers (median 0.87). The upper bound R_S is within 0.05 of R in every cell.
5. **Certifying robustness is not cheap.** Adaptive stop-at-first-failure gives R exactly, but saves much only for unreliable models (1.6–5.2 of 13 generations). For the most reliable cells it still needs 10.5–12.1 of 13, because a robust answer must be checked under every framing. No fixed subset gives a valid lower bound on R without assumptions (T11).
6. **At equal budget, neither strategy dominates.** With 3 or 5 generations per task, we compared running all 13 framings on a task sample with running a selected subset on all tasks. The R errors were similar (0.004–0.09). The subset strategy was better where the hardest framing is shared, and task sampling where it is not (Llama GSM8K, Mistral ARC).

## 5. Decision
- **No algorithmic novelty.** The best-performing method is standard greedy coverage, matched by a simpler ranking heuristic. The Stage D/E certificate algorithm is inapplicable to this question.
- **LIMITED GO** for a short supplementary section, "Budgeted audits", with this table and the practical recommendation:
  - run the benchmark prompt plus the framings that were hardest for previous models (a brevity request first);
  - use the full 13-framing audit, or task sampling, when a certified reliability estimate is needed.
- **Failure cases are reported**: Granite GSM8K, Qwen3.5 ARC and Mistral, where model-specific failures do not transfer.
