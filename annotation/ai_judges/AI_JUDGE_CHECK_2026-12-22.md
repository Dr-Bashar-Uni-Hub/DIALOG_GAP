# AI-judge check of annotation sheets (22 Dec 2026)
Sheets A and B were filled in by AI tools, not humans: A by Gemini, B by ChatGPT (as reported by the annotators; exact model versions and prompts unknown).
Both files were completed 4-8 minutes after distribution. Questions, gold answers and responses are unaltered in both (0 rows changed).
- Gemini vs ChatGPT: agreement 0.693, kappa 0.548 (1,210 items).
- Agreement with the scorer on the 600 random resolved items: Gemini 0.962, ChatGPT 0.985. All 6 cells are >= 0.95 for ChatGPT. For Gemini, 5 cells are >= 0.95; Mistral GSM8K is 0.80, all from Gemini marking answer-first FINAL lines as no_answer; no answer was contradicted.
- 610 scorer-unresolved items: the judges agree on only 43%. Gemini mostly says no_answer (488); ChatGPT mostly says incorrect (299) or correct (154).
- 372 items where the judges disagree; 355 of them are "no_answer vs a committed answer" (an interpretation question).
- Neither tool contradicts its own extracted answer (0 of 699 for Gemini, 0 of 1,015 for ChatGPT).
Status: AI-judge labels only. Not human annotation; must not be reported as such.
