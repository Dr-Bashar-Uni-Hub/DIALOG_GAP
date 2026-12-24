# DG2 protocol addendum 3: replication on current open models

**Written:** 23 December 2026, before any output from the models below existed.
**Status:** a replication added after the main results were seen, prompted by the concern that the three main-study models date from 2024. It must be reported as a replication added later, not as part of the pre-registered design.

## Models (single NVIDIA L4, bf16, same settings as dg2-1.0)
1. **Qwen/Qwen3.5-9B** (Alibaba, Feb 2026, Apache-2.0). It is the successor family of Qwen2.5.
   - Text-only engine mode: the vision encoder is not loaded.
   - **Thinking mode switched off** (`enable_thinking=False` in the chat template), so that it answers directly like the main-study models under the same 1,024-token limit.
2. **ibm-granite/granite-4.1-8b** (IBM, Apr 2026, Apache-2.0). It is a non-reasoning instruct model from a family not in the main study.

**Fallback, fixed now:** if Qwen3.5-9B cannot be loaded on the L4, or still emits non-empty `<think>` reasoning in more than 5% of its first 512 outputs, it is replaced by **mistralai/Ministral-3-8B-Instruct-2512** (Dec 2025, Apache-2.0, successor of Mistral-7B). The reason is recorded.

Revisions are resolved to commit hashes at run time and recorded.

## Design
Everything is identical to dg2-1.0, plus the addendum 1 conditions:
- the same 1,000 confirmatory tasks;
- the same 21 conditions (F0–F7, S1–S5, C0, K1–K5, P0, P1), the same frozen `dg2.py` code, greedy decoding, the same seeds, and the 200-prompt determinism check;
- the two addendum 1 conditions, B1 ("Answer briefly.") and R1 (rude without a brevity request).

That makes 23,000 generations per model.

The only code differences are in the model-loading wrapper: the chat-template switch for thinking and the text-only engine flag. The rest of `dg2.py` is unchanged, including generation, scoring and analysis.

## Endpoints and decision rules (fixed now)
- **E1, E2, E3 and the addendum 1 comparisons** are run exactly as pre-specified, with strict automatic labels. Scorer-unresolved outputs are reported, and the optimistic rule is given as sensitivity.
- **Replication criteria:** a finding replicates if it holds in the same direction, with a 95% CI or test excluding the null, in at least one of the two new models on the dataset where it held in the main study:
  1. gap A − R greater than 0;
  2. sampling AUROC − verbal AUROC greater than 0;
  3. fragile answers give way more under pushback (odds ratio greater than 1);
  4. B1 below F0 on GSM8K.
- **Every result is reported whether or not it replicates.** A finding that fails to replicate is described as limited to older models.
- **No human or AI-judge annotation is planned for these models.** The main study showed the scorer is 96% accurate where it gives a label. Unresolved rates are reported, and if one exceeds 10% in a cell, that cell is flagged as uncertain.
