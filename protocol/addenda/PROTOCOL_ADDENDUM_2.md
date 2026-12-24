# DG2 protocol addendum 2: change to annotation plan

**Written:** 22 December 2026, before any human labels for this plan existed.
**Status:** a deviation from dg2-1.0 §4, which planned two independent human annotators labelling the same 1,210 items. It must be reported as a deviation.

## What happened
The two annotation sheets (1,210 items each) were completed by AI tools instead of people: sheet A by Gemini, sheet B by ChatGPT (as reported by the annotators; exact model versions and prompts to be documented). They are kept unchanged as **AI-judge labels** and are never reported as human annotation. Their check is in `AI_JUDGE_CHECK_2026-12-22.md`:
- On 600 random scorer-resolved items, Gemini agrees with the scorer 96.2% of the time and ChatGPT 98.5%.
- On the 610 scorer-unresolved items, the two tools agree 43.4% of the time.
- The headline conclusions are the same under scorer, Gemini and ChatGPT labels (`sensitivity_labels.py`).

No second human annotator is available.

## New plan
- **Human annotator:** one person, the first author, labelling by hand without AI tools.
- **Items:** 200, drawn with `random.Random(20261222)`:
  - 100 sampled from the 372 items where Gemini and ChatGPT disagree;
  - 100 sampled from the 838 items where they agree.

  They are shuffled and renamed H001–H200.
- **Blinding:** the sheet shows only the dataset, question, gold answer and response. The model, the conversation condition, the scorer label and both AI labels are in a separate key file (`human_sheet_200_KEY.csv`), which the annotator does not open until the sheet is finished.
- **Rules:** the same as the annotator instructions of 22 December 2026. Judge only the final committed answer. A later explicit restatement replaces an earlier answer. Conflicting answers with no clear final one, or no answer at all, count as `no_answer`.

## How it is used (fixed now)
1. Report each AI judge's and the scorer's agreement with the human, separately for the two strata. The "agree" stratum estimates shared AI error.
2. **Final labels for the 1,210 annotated items:**
   - items the human labelled: the human label;
   - other items where Gemini and ChatGPT agree: their shared label;
   - other items where they disagree: the scorer's label (strict). As sensitivity analyses, also report each AI judge's labels and the optimistic rule.
3. All other outputs keep the automatic scorer label, as pre-registered.
4. Report as limitations: a single, non-independent (author) human annotator, so no human-to-human agreement figure is available; and use of commercial AI judges.
