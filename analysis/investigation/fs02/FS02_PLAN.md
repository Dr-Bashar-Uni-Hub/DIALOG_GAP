# FS02 analysis plan (written 24 Dec 2026 before running fs02_selection.py)
Question: with F0 always run, can a fixed subset of k of the 12 other framings, chosen on held-out data, detect most fragile answers and tightly upper-bound R at lower cost?
Data: 10 cells (5 models x 2 datasets), strict scorer labels, FRAME13, existing archive only.
Target: fragile = F0-correct task that fails >=1 of the 13 framings. Recall@k = share of fragile tasks caught by F0+S.
Bound: R_S = share correct under F0+S (always >= R). Error = R_S - R.
Cost: generations per task (1+k) and mean output tokens of the chosen framings (measured per model).
Methods: random (exact mean over all subsets), accuracy-ranked (lowest training accuracy), greedy max coverage (standard, (1-1/e)), cost-aware greedy (coverage per token), oracle best subset on test data (reference only), adaptive stop-at-first-failure (exact R; cost reported).
Previous certificate-driven selection (Stage D/E T8/T9) is not applicable: with unobserved framings its guarantee over all 13 is 0 (T11); recorded as excluded with that reason.
Validation: primary = leave-one-model-out within dataset (select on 4 models, test on the 5th); secondary = 5-fold CV over tasks within cell.
Pre-specified budgets: k = 2 and k = 4. Uncertainty: 1,000 bootstrap resamples of test tasks for recall differences (greedy - random, greedy - ranked).
Success (useful heuristic): greedy recall@2 exceeds random by >= 0.10 with CI excluding 0 in at least 6 of 10 LOMO cells. Even if met, the method is standard greedy coverage: originality claim = none; contribution = practical guidance and cost figures.
Equal-budget estimation check: G = 3 and 5 generations per task; A = all 13 framings on a random G/13 share of tasks (unbiased, simulated 2,000 draws); B = F0 + greedy subset of G-1 framings on all tasks (upper bound). Compare mean absolute error for R.
