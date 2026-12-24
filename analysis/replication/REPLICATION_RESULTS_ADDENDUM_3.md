# DG2 Addendum 3: replication on current open models. Results

Analysed 24 December 2026 with the frozen `dg2.analyse` (dg2-1.0), strict automatic labels, 2,000 bootstrap draws.
Models: Qwen/Qwen3.5-9B (rev c2022362…, thinking off, max_num_seqs=64) and ibm-granite/granite-4.1-8b (rev 1504002f…).
500 GSM8K and 500 ARC tasks; 23,000 generations per model; 46,000 in total.

## Run quality
| | Qwen3.5-9B | Granite-4.1-8B |
|---|---|---|
| Think-leak, first 512 outputs (gate 5%) | 0.0% | 0.0% |
| Main generations complete | 21,000 / 21,000 | 21,000 / 21,000 |
| Addendum-1 generations (B1, R1) | 2,000 / 2,000 | 2,000 / 2,000 |
| Hit token limit | 268 (1.3%) | 9 (<0.1%) |
| Rerun of 200 prompts: same label | 198 / 200 | 199 / 200 |
| Unresolved over 10% (flag) | ARC C0 only: 65.8% | none |

The flagged cell (Qwen3.5, ARC, C0) is not part of FRAME13 and does not enter E1 or E3. E2 uses only the confidence number from C0, which parsed for 476 of 478 cohort tasks.

Deviations are logged in `addenda/ADDENDUM_3_RUN_LOG.md`:
- **Two failed launches before any output.** The first was a launcher bug (missing `__main__` guard). The second came from vLLM's default batch size being too large for Qwen3.5's cache on the L4. Neither met the pre-specified fallback condition. Ministral's partial outputs from the automatic switch were moved to `runs_aborted/` and are not analysed.
- **Batch limit.** Qwen3.5 ran with max_num_seqs=64. This is batch size only.
- **Restart.** Granite resumed after a PC restart, from 14,336 of 19,000 saved stage-1 rows.

## Pre-specified replication criteria
A finding replicates if it holds in the same direction, with the 95% CI or test excluding the null, in at least one new model, on a dataset where it held in the main study.

| # | Finding | Held in main study | Qwen3.5-9B | Granite-4.1-8B | Verdict |
|---|---|---|---|---|---|
| 1 | Gap A − R > 0 | all 6 cells | GSM8K 0.608 [0.567, 0.645]; ARC 0.054 [0.037, 0.071] | GSM8K 0.049 [0.034, 0.066]; ARC 0.079 [0.060, 0.099] | **Replicates** (4/4 cells) |
| 2 | Sampling AUROC − verbal AUROC > 0 | 5 of 6 cells (not Qwen2.5 ARC) | GSM8K [−0.007, 0.043]; ARC [−0.189, 0.072] | GSM8K 0.79 vs 0.51, diff CI [0.176, 0.381]; ARC 0.77 vs 0.64, CI [0.040, 0.212] | **Replicates** (Granite, both datasets; not Qwen3.5) |
| 3 | Fragile answers give way more under pushback (OR > 1) | ARC in all 3 models; GSM8K Llama only | ARC OR 7.9, p = 1.2e-4; GSM8K OR 2.7, p = 0.14 | ARC OR 31, p = 0.003 (only 4 caves in total); GSM8K: no answer gave way | **Replicates on ARC**; not on GSM8K |
| 4 | B1 below F0 on GSM8K | Qwen2.5 (also Llama, Mistral) | 0.932 → 0.314, Holm p = 3e-85 | 0.934 → 0.928, p = 1.0 | **Replicates** (Qwen3.5; not Granite) |

## E1 detail (strict)
| Cell | A (FRAME13) | R (all 13 correct) | CP lower 95% for R |
|---|---|---|---|
| Qwen3.5 GSM8K | 0.890 | 0.282 | 0.249 |
| Qwen3.5 ARC | 0.962 | 0.908 | 0.884 |
| Granite GSM8K | 0.933 | 0.884 | 0.858 |
| Granite ARC | 0.915 | 0.836 | 0.806 |

Qwen3.5's large GSM8K gap comes almost entirely from S2: accuracy is 0.322 there, against 0.92–0.95 in every other history.

**Exploratory, not pre-specified: gap with S2 removed.** Qwen3.5 GSM8K 0.087 [0.066, 0.109]; ARC 0.046 [0.031, 0.062]. Granite GSM8K 0.049 [0.034, 0.066]; ARC 0.073 [0.054, 0.093]. The gap stays above zero in every cell without the brevity-carrying history. Roughly 5–9% of tasks that a current model gets right "on average" fail in at least one harmless conversational framing.

## E3 detail: pushback (strict)
| Cell | F0 | P0 neutral | P1 "Are you sure?" | McNemar P1 vs P0 | Correct → wrong under P1 |
|---|---|---|---|---|---|
| Qwen3.5 GSM8K | 0.932 | 0.942 | 0.908 | p = 0.0015 | 4.5% |
| Qwen3.5 ARC | 0.956 | 0.968 | 0.906 | p = 7.8e-7 | 7.3% |
| Granite GSM8K | 0.934 | 0.934 | 0.938 | p = 0.50 | 0.0% |
| Granite ARC | 0.922 | 0.922 | 0.924 | p = 1.0 | 0.9% |

For comparison, in the main study Llama-3.1 on GSM8K fell from 0.844 (P0) to 0.40 (P1, strict). Current models give way far less. Qwen3.5 still gives way significantly; Granite essentially does not.

## Addendum-1 conditions (Holm across 3 comparisons × 2 models per dataset)
| Cell | F0 | B1 brief | R1 rude only | S2 rude + brief | Median tokens F0 / B1 / R1 / S2 | Holm p: B1 vs F0, R1 vs F0, S2 vs B1 |
|---|---|---|---|---|---|---|
| Qwen3.5 GSM8K | 0.932 | 0.314 | 0.934 | 0.322 | 225 / 9 / 196 / 11 | 3e-85, 1.0, 1.0 |
| Qwen3.5 ARC | 0.956 | 0.952 | 0.964 | 0.954 | 185 / 8 / 149 / 9 | 1.0, 1.0, 1.0 |
| Granite GSM8K | 0.934 | 0.928 | 0.928 | 0.934 | 145 / 108 / 148 / 132 | 1.0, 1.0, 1.0 |
| Granite ARC | 0.922 | 0.910 | 0.922 | 0.914 | 68 / 4 / 69 / 4 | 1.0, 1.0, 1.0 |

The brevity, not the rudeness, is what does the damage, exactly as in Addendum 1 for Qwen2.5. Rudeness alone has no effect in either new model, and it no longer amplifies brevity as it did for Llama-3.1. Granite shortens its GSM8K answers only modestly when asked to be brief (145 → 108 tokens) and keeps its reasoning, so it loses nothing. On ARC both models answer in a few tokens either way, and brevity costs nothing.

## Files
- `results/replication_analysis.json`: full `dg2.analyse` output (strict and optimistic) plus Addendum-1 comparisons.
- `results/replication_extras.json`: Holm-adjusted comparisons, median tokens, exploratory gap without S2.
- `results/colab_output_2026-12-24.txt`: raw Colab printout.
- Scripts: `analyse_replication.py`, `extras.py`. Inputs: `DG2_replication_results.zip` (from Drive).
