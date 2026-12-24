# Originality recovery: one bounded restart, not another loop

## Decision as of 17 December 2026

**GO for independent feasibility and novelty review only. HOLD for new large-scale experiments, submission, or claiming an original research breakthrough.** The exactness and synthetic results are mathematically interesting, but at present the verified data do not justify a claim that the structural certificate is a superior evaluator. The full archive is intended to let an independent reviewer challenge, not simply endorse, the project.

### Priority 1 — Partial co-observation rather than independent edge pricing

**Question:** Given actual partial task-history co-observations (a subset of histories on each task, with full joint labels on that subset), can we characterize sharp universal reliability, and select additional co-observation actions under genuine access restrictions and shared response costs? Specify the admissible evidence hypergraph and whether populations agree. Look for a provably nontrivial tractable exactness/identifiability theorem for a structured hypergraph class (e.g. bounded-width overlaps); compare atom LP and classical local-marginal consistency/junction-tree methods. Consistency of local distributions does not mean the global all-correct mass is uniquely identified; a Markov conditional-independence assumption is an additional model restriction, not a consequence of overlap. Do not simply use a graphical-model factorization as a claimed sharp worst-case theorem.

**Why worth investigating:** the ARC and GSM8K empirical identification intervals behave very differently when pairwise joint evidence replaces one anchor plus disagreement summaries. A specific evidence restriction (joint access forbidden across evaluator silos, legal archive constraints, or legacy partial observations) gives a genuine reason direct full-vector estimation may be unavailable. Without a real restriction the contribution loses relevance.

**Required output:** one precise theorem with proof, assumptions and counterexample separating it from generic atom LP; a nontrivial algorithm with verified exactness or a meaningful guarantee on a stipulated structured instance class. A small independently implemented oracle check is permissible. Stop if the result reduces to standard Boolean bounds or an existing graphical-model result.

### Priority 2 — Cost-aware evidence acquisition with a fair baseline

**Question:** Under explicit action costs, which additional co-observations optimally reduce the identification interval or certify a threshold? Account for shared endpoint calls; if a task subset of histories is observed, all lower-order summaries inside it follow for free. Different tasks may require different resources. Distinguish actual cost, label cost, and expected cost. Include calibration/confirmation separation or simultaneous valid family coverage; do not use post-selected per-graph intervals as if prespecified.

**Mandatory baselines:** unrestricted full-vector direct estimate; direct stop-on-first-failure for an all-correct-only endpoint (when scoring is deterministic, this determines the conjunction); cost-matched random subset action; reasonable greedy; atom-LP oracle for small instances; prior probability-bound/graph algorithms suited to the exact evidence type. The direct comparator is unavailable only under an explicitly justified access constraint, and must still be shown conceptually. PromptEval is related but estimates a different endpoint; compare only if the estimands align or clearly define what is being compared. Do not claim an inference saving based on a drop in number of pairwise summary statistics.

**Required output:** an actual algorithm with nontrivial proof (e.g. exactness on a meaningful structured class, approximation guarantee, or formal necessary condition for advantage), cost accounting under co-observation, and at least one adversarial counterexample. A practical advantage must be demonstrated on a held-out real or realistically restricted evaluation, not solely on resampling the same 100 pilot tasks. A sound impossibility/dominance theorem can be valuable if independently shown original and nontrivial.

### Priority 3 — Measurement validity (necessary, not sufficient for originality)

Design a blinded, double-annotated review of the pilot labels, with a frozen scoring rubric, ambiguity/adjudication process and semantic check. Do not treat archived V2 manual transcriptions as independently validated. Separate simulated scripted histories from genuinely generated multi-turn histories; if generated histories create different task distributions, explicitly redefine the endpoint. This could strengthen empirical research but adding models alone is not a novel theorem. For a follow-up, freeze exact checkpoints, task splits, costs, stopping and analysis before inference. The 1,000 prepared but unrun tasks must not be reused as if analyzed.

## Closest literature and checks to perform

These verified sources establish that several candidate claims already have important antecedents. Read full papers and compare formulations (not merely titles), exact information sets, complexity assumptions, cost regimes, and what is genuinely absent in prior work.

- Hailperin (1965), DOI 10.1080/00029890.1965.11970533 — general Boolean atom LP.
- Prékopa and Gao (2005), DOI 10.1016/j.dam.2004.03.003 — LP aggregation and disaggregation for union bounds.
- Boros and Lee (2026), Math. Oper. Res. 51(1), 134–148; preprint https://arxiv.org/abs/2110.10672 — LP aggregations and pseudo-Boolean functions.
- Yang, Alajaji and Takahara (2019), DOI 10.1080/03610918.2018.1468459 — individual and pairwise-event probability bounds.
- Scozzari and Tardella (2018), DOI 10.1016/j.dam.2018.03.012 — complexity of graph-based union bounds.
- Kaski, Mannila and Mohapatra (ESA 2026), DOI 10.4230/LIPIcs.ESA.2026.129 — hardness of optimal union probability interval using intersections.
- Wainwright and Jordan (2008), DOI 10.1561/2200000001 — local versus global marginal polytopes and tractable graphical inference under assumptions.
- Polo et al. (NeurIPS 2024), https://arxiv.org/abs/2405.17202 — multi-prompt performance distribution under practical budgets. Different target from the all-correct conjunction.
- CheckList, HELM, Lu et al., Sclar et al., Elazar et al., PromptBench and Hua et al. are relevant empirical evaluation prior art (see the full manuscript bibliography).
- Search additionally for stochastic Boolean function evaluation (conjunction/series systems, sequential testing), experimental design under co-observation costs, missing-data/partial identification bounds, marginal consistency on acyclic hypergraphs, and adaptive confidence bounds. Early stopping by evaluating until the first failure is an established logical/test baseline, not new theory. See example sequential inspection literature: https://www.sciencedirect.com/science/article/pii/S0166218X99000979. The literature list is a targeted initial audit, not an exhaustive novelty search.

## Finite gates — Yahya's stopping rule

| Gate | Deliverable | GO only if | STOP / HOLD if |
|---|---|---|---|
| G1, independent originality review | Claim-by-claim nearest-prior-art matrix and mathematical critique; classify each claim old, variant, plausible new, false, or unverified. | At least one precise candidate differs substantively from nearest art and a reason the evidence restriction matters in practice. | If only generic LP/min-cut/DP or minor reframing remains: STOP ambitious version. |
| G2, single proof / algorithm sprint | One target result with proof, assumptions, counterexample, algorithm, exact oracle tests or rigorous falsification. | A defensible theorem or nontrivial algorithmic guarantee survives adversarial review and no equivalent prior theorem has been found. | If false, vacuous, or known: STOP that direction; one alternative only if clearly different from it. |
| G3, pilot design gate | A frozen, bounded cost comparison with the required baselines; predefine success and actual resource measurement. | Valid score/semantic audit plan; access restriction plausible; primary endpoint/criteria frozen before tests. | If required access model is artificial or direct baseline cannot be fairly compared: HOLD and revise once, otherwise STOP. |
| G4, one confirmation | Independent data and model confirmation under the frozen plan. | Evidence supports the theorem-driven distinct claim or rigorous negative theorem; results reproducible. | If no meaningful effect/advantage where claimed: report negative result and stop. |

The next deliverable should be G1 only. Do not authorize G2–G4 or any large new data downloads until the author approves the G1 assessment. No phase inflation, repeated tuning to rescue failed metrics, or invented validation. A successful analytic result may motivate a new paper; a failed review confirms that the shorter exploratory paper is the sensible endpoint.
