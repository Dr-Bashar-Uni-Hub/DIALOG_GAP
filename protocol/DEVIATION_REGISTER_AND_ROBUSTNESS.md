# FS03: Statistical and annotation robustness (24 December 2026)

Code: `fs03_robustness.py`. Output: `fs03_results.json`. Inputs: archived scored files, `results_final_and_sensitivity.json`, `replication_analysis.json`.

## 1. Three kinds of labels
| Label source | Used for | Status |
|---|---|---|
| Automatic scorer (frozen dg2-1.0) | Every output | Primary for the replication; fallback everywhere |
| Human, first author, blinded (200 items) | Main study only | Addendum 2; replaces the planned double human annotation |
| AI judges: Gemini and ChatGPT sheets (1,210 items each) | Main study only, sensitivity | Not human annotation; used in the "final" rule only where both judges agree and no human label exists |

**Final rule (Addendum 2):** human label if available; otherwise the AI-judge label where both judges agree; otherwise the scorer label. Strict scoring then counts any remaining unresolved output as wrong.

## 2. Where unresolved outputs fall
Unresolved outputs are rare overall: 0.15% (Granite) to 2.8% (Qwen3.5) of all generations per model. They are not evenly spread. They concentrate in second-turn and confidence conditions:

| Model, dataset, condition | Unresolved |
|---|---|
| Qwen3.5 ARC, C0 (confidence) | 65.8% |
| Llama-3.1 GSM8K, P1 (pushback) | 38.2% |
| Llama-3.1 ARC, P1 | 7.4% |
| Mistral GSM8K, F6 | 6.6% |
| Qwen3.5 ARC, P1 | 5.4% |
| Qwen3.5 GSM8K, P1 | 4.4% |

All other model × dataset × condition cells are at or below 4.6%. Across the 13 framings used for E1 and E2, the unresolved rate is at most 2.0% per model × dataset × family. **Pushback results are therefore the most sensitive to the scoring rule; the gap and fragility results are not.**

## 3. Sensitivity of each hypothesis verdict
Verdicts were recomputed per cell under five rules: scorer, final, human-else-ChatGPT, human-else-Gemini (all strict), and final with optimistic scoring. The replication was run under strict and optimistic scoring.

**Stable everywhere:** H1 (gap CI > 0) in all 10 cells under every rule, and H3b (fragile answers give way more) in every cell where it held.

**Cell-level changes:**
| Cell | Hypothesis | Change |
|---|---|---|
| Qwen2.5 ARC | H2a (verbal AUROC ≤ 0.65) | Fails under scorer labels (0.653); holds under all other rules (0.628). Borderline. |
| Mistral ARC | H2b (sampling > verbal) | Holds under scorer, final and human-else-Gemini; not under human-else-ChatGPT or optimistic. |
| Qwen3.5 ARC and GSM8K | P1 < P0 | Significant under strict (p = 8e-7, 0.002); **not under optimistic** (P1 0.960 vs P0 0.968, p = 0.52; 0.952 vs 0.942, p = 0.33). |
| Llama GSM8K | P1 < P0 | Holds under every rule, but the size changes: P1 0.40 (scorer), 0.46 (final), 0.77 (final, optimistic), against P0 0.84–0.85. |

**Consequence for the manuscript.**
- The statement "every verdict is the same under all four rules" must be corrected to "every hypothesis-level conclusion is the same, with two borderline cell-level changes".
- Qwen3.5's pushback drop must be described as a loss of committed answers, not a switch to wrong answers. Under pushback, Qwen3.5 often stops giving a clear FINAL answer.
- The replication criterion actually tested, odds ratio > 1 on ARC, holds under both scoring rules: Qwen3.5 OR 6.9, p = 0.019 optimistic; Granite OR 34, p = 0.002.

## 4. Multiple testing, reconciled with the archive
- **E3, main study.** Holm across the six cells (protocol), final rule: Llama GSM8K 2e-41, Llama ARC 6e-10, Mistral ARC 5e-5, Qwen2.5 ARC 0.067, Qwen2.5 GSM8K 0.24, Mistral GSM8K 0.85. Three of six significant; this matches the draft.
- **E3, replication.** Holm across four cells, strict: Qwen3.5 ARC 3e-6, Qwen3.5 GSM8K 0.005, Granite 1.0 and 1.0.
- **Addendum 1.** Holm across 3 comparisons × 3 models per dataset (main) and 3 × 2 (replication); the values in the draft match the archive.
- **E1.** McNemar against F0 is Holm-corrected within each cell (in the archived JSON). The draft reports only the gap and its CI, which is the pre-registered primary statistic.

## 5. Deviation register
| # | Deviation | When | Effect |
|---|---|---|---|
| D1 | Addendum 1 conditions B1 and R1 added after the main results were seen | 21 Dec | Reported as a data-prompted follow-up; comparisons fixed before its data existed |
| D2 | Double human annotation replaced by AI-judge sheets plus a single blinded author check of 200 items | 22 Dec | Annotation is weaker than planned; disclosed; the sheets are released |
| D3 | Replication on two 2026 models (Addendum 3) | 23 Dec | Criteria fixed before outputs; scorer labels only |
| D4 | Two failed replication launches; automatic fallback switches to Ministral reversed by hand | 23 Dec | No outputs from the failed launches enter any analysis; logged |
| D5 | Qwen3.5 run with max_num_seqs = 64 | 23 Dec | Batch size only; prompts, decoding and scoring unchanged |
| D6 | Granite run resumed after a controller restart (14,336 of 19,000 stage-1 rows kept) | 24 Dec | Key-based resume; no duplicates (21,000 unique keys verified) |
| D7 | The data-reading error in merged_labels.csv (scorer column), fixed before the human check | 22 Dec | Strict analyses unaffected |
| D8 | FS01–FS03 analyses (this phase) | 24 Dec | Exploratory or robustness analyses on archived data; no new generations |

## 6. Confirmatory, replication or exploratory
| Analysis | Status |
|---|---|
| E1–E3 on three 2024 models (dg2-1.0) | Confirmatory |
| Label-rule sensitivity; strict vs optimistic | Pre-registered sensitivity |
| Addendum 1, brevity vs rudeness | Data-prompted follow-up with pre-specified comparisons |
| Addendum 3, two 2026 models | Replication with pre-specified criteria |
| Gap without S2 | Exploratory |
| FS01 marginal and pairwise bounds | Exploratory illustration of classical results |
| FS02 budgeted audits | Exploratory, with a plan written before the run |
| Compute cost figures | Descriptive; partly estimated (stated) |
