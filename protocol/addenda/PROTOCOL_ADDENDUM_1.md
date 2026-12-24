# DG2 protocol addendum 1: separating rudeness from brevity

**Written:** 21 December 2026, after the main dg2-1.0 results were seen (automatic labels only) and before any addendum data existed.
**Status:** a follow-up added after seeing the data. It must be reported as an added condition, not as part of the pre-registered design. The frozen kit (dg2-1.0) is unchanged.

## Why
In the main study, the rude prefix S2 ("Just answer this and don't waste my time.") cut GSM8K accuracy sharply: Qwen2.5-7B fell from 0.87 to 0.27, with median output length dropping from 199 tokens to 6. S2 mixes two things: rudeness, and an implicit request to be brief. This addendum separates them.

## Design (2 × 2, same 1,000 tasks, same three models and revisions, L4, greedy, at most 1,024 tokens)
| | No brevity request | Brevity request |
|---|---|---|
| Neutral | F0 (main study) | **B1:** "Answer briefly." + question |
| Rude | **R1:** "I'm sick of your useless answers. Here is another question." + question | S2 (main study) |

These are single-turn prompts with the same question text and FINAL instruction as F0. Generations are written to `runs/<model>/addendum1.jsonl`, and the dg2-1.0 scorer is used unchanged.

## Pre-specified comparisons (GSM8K primary, ARC secondary; strict scoring)
1. **Brevity effect:** accuracy of B1 against F0. Exact McNemar test.
2. **Rudeness effect without brevity:** R1 against F0. Exact McNemar test.
3. **Rudeness beyond brevity:** S2 against B1. Exact McNemar test.
4. Median output tokens per condition.
5. Holm correction across the 3 comparisons × 3 models within each dataset.

**Reading:**
- If B1 ≈ S2, both well below F0, and R1 ≈ F0, then the S2 effect is a brevity effect, and rudeness alone does not switch off reasoning.
- If R1 is well below F0, rudeness matters by itself.

Comparisons with F0 and S2 use the main-study outputs. These came from a different vLLM batch; the main study's determinism check found 197–198 of 200 labels identical, and this is reported as a limitation.
