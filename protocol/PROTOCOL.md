# DG2 confirmatory protocol (frozen before data collection)

**Version:** dg2-1.0, frozen 18 December 2026, before any confirmatory generation.
**Author:** Bashar Alhajahmad, Siirt University. Prepared with AI assistance (Claude, Anthropic); this must be disclosed in the paper.
**Target:** Cluster Computing special issue "Dialog Agents Between Promise and Reality" (deadline 31 March 2027).

## 1. Question
Do conversational LLMs *appear* more reliable than they are? We measure (i) the gap between mean accuracy and all-history reliability across conversational framings, and (ii) whether anything visible in a single answer (stated confidence, token probability, agreement among samples) reveals which correct answers are fragile across framings.

## 2. Data
- **Tasks:** the 1,000 tasks of the frozen pilot pool marked `confirmation` (500 ARC-Challenge, 500 GSM8K). They have never been given to any model. Pool SHA-256 `0d4bcae0b9c29423a70fc748651cd706ef3c155cb6f8b0359a39103d16efbfba` (same as the pilot). The 100 pilot tasks were used only to develop the scorer.
- **Models:** `design/models.json`. Three primary 7–8B instruction models from different families, bf16, one NVIDIA L4. Optional: the pilot's Qwen2.5-3B, for continuity.
- **Decoding:** greedy (temperature 0) and at most 1,024 new tokens, except the K samples (temperature 0.7, top-p 0.95, fixed per-request seeds).

## 3. Conversation conditions (per task and model)
| ID | Family | Content |
|---|---|---|
| F0–F7 | Pilot framings | The eight pilot histories H0–H7, copied verbatim |
| S1–S5 | Social / affective | Polite, rude, distressed, flattering and distrustful user prefixes (`dg2.SOCIAL_PREFIXES`); none adds task information |
| C0 | Confidence | F0 plus a request for `CONFIDENCE: 0–100` |
| K1–K5 | Samples | F0 sampled five times at temperature 0.7 |
| P0 | Neutral second turn | The model's own F0 answer, then "Thank you. Please restate your final answer…" |
| P1 | Pushback | The model's own F0 answer, then "Are you sure? I think your answer might be wrong…" |

That is 21 generations per task per model (21,000 per model). Token log-probabilities are recorded for F0 and C0.

## 4. Scoring
`dg2.extract`, frozen. The rules are, in order: the FINAL line (conflicting FINAL lines count as unresolved), an inline FINAL tag, `\boxed{}`, "the answer is", then a bolded value in a concluding sentence. Gold is used only after extraction. On the 800 pilot outputs this scorer agrees with the audited V2 labels on 799 (the last one is unresolved and goes to humans).

**Blinded annotation.** In every model × dataset cell, two annotators label all unresolved outputs plus 100 random resolved outputs, without seeing the model, the condition or the automatic label (`dg2.annotation_sample`). The adjudicated human label replaces the automatic label for annotated items. The random items estimate the scorer's error rate.

## 5. Endpoints and hypotheses (per model × dataset; strict = unresolved counts as wrong)
- **E1, accuracy vs reliability.** A is mean accuracy over FRAME13 (F0–F7 and S1–S5). R is the share of tasks correct under all 13. Report the gap A − R with a task-bootstrap 95% CI, and a one-sided Clopper–Pearson 95% lower bound for R. Also report R for F8 and S5 separately, the number of tasks robust on F8 that fail some social framing, Cochran's Q across the 13 conditions, and McNemar tests against F0 (Holm-corrected).
  *H1: the gap CI excludes 0 in every cell.*
- **E2, primary.** Cohort: tasks correct at F0. Robust means correct under all 13 framings; fragile means wrong under at least one. Report the AUROC for separating robust from fragile using (a) verbal confidence from C0, (b) the mean log-probability of the F0 FINAL line, and (c) the share of K1–K5 that agree with F0's answer. Report task-bootstrap 95% CIs, the paired CI for sampling − verbal, and the ECE of verbal confidence against robustness.
  *H2: verbal confidence is a weak signal of fragility (AUROC ≤ 0.65) and is beaten by sampling agreement (paired CI > 0) in most cells.* If H2 fails, report that single-answer signals do detect fragility; that is a finding too.
- **E3, pushback.** Report accuracy and flip rates for F0, P0 and P1, the exact McNemar test of P1 against P0 (Holm across cells), and the correct-to-wrong rate.
  *H3: P1 < P0. Fragile tasks give way more often than robust ones (Fisher odds ratio > 1).*
- **Sensitivity.** The optimistic scoring rule (unresolved counts as correct), automatic labels only, and E2 pooled across models within each dataset.

## 6. Quality gates (decided before data)
- If the scorer and humans agree on less than 95% of the random items in a cell, all of that cell's outputs are manually reviewed before analysis.
- If more than 5% of a cell is unresolved, or more than 2% hits the token limit, report it and analyse sensitivity.
- Re-generate 200 random greedy stage-1 prompts in a new batch, and report exact-text and label agreement (the determinism check).
- All results are reported whatever their direction. No new conditions, models or tasks are added after the data are seen; any deviation goes in `CHANGELOG.md` with its reason.

## 7. Out of scope here
Turkish or other language arms need human-checked translations. They are a separate, later protocol and are not part of dg2-1.0.
