# Human check results (23 Dec 2026; PROTOCOL_ADDENDUM_2)
Annotator: first author, blinded, by hand; 200 items (100 where the AI judges disagree, 100 where they agree; seed 20261222). All 200 complete; 0 internal inconsistencies.
- Scorer, where it gave a label (77 items): agrees with the human on 96.1% (3 errors: scorer incorrect, human correct).
- Scorer-unresolved items (123): the human found a committed answer in 64% (52 correct, 27 incorrect, 44 no answer).
- AI judges vs human: agree stratum 88% for both (kappa 0.785); disagree stratum ChatGPT 47% (kappa 0.27), Gemini 35% (kappa -0.02). All 12 errors in the agree stratum were shared "no_answer" where the human found an answer (mostly Llama long or truncated answers).
- Headline results are unchanged under final, scorer, human+ChatGPT and human+Gemini labels (results_final_and_sensitivity.json).
- Exception: Llama GSM8K pushback (P1) accuracy is 0.40 strict, 0.46 under the final rule, 0.52 under human+ChatGPT, and about 0.64 when calibrated by the human sample (neutral P0 is 0.844). The drop is real but smaller than strict scoring showed; much of the apparent collapse was unreadable long answers.
- Fixed during this step: the scorer column in merged_labels.csv had shown "incorrect" for unresolved outputs (a data-reading error); rebuilt from scored.jsonl.gz. The strict analyses were unaffected.
