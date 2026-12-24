# Claim register — DIALOG-GAP

This is a scientific status ledger, not an assertion that every statement is novel. The full manuscript contains proofs as reconstructed from the frozen inventory, and all assumptions must be checked by an independent reviewer. Each result has exactly one status: **documented analytic**, **replayed computational**, **archived computational**, **negative result**, or **open**. Novelty is not certified by any of the statuses.

| ID | Claim / result | Evidence and scope | Status |
|---|---|---|---|
| T1 | Sharp single-anchor worst-case cut-cover bound | Exact anchor success p, only upper pair disagreement constraints; packing dual and mass construction. 360 LP oracle checks replay, error 3.33e-16. | Documented analytic; replayed computational |
| T2 | Fixed graph polynomial separation | Rational upper-bound graph; global mincut; polynomial LP-separation principle, not iteration bound for MILP row generation. | Documented analytic; established primitives |
| T3 | Monotone, non-submodular selection | Three-vertex path, individual edges insufficient; both yield a positive bound. | Documented analytic counterexample |
| T4 | NP-hard budgeted selection | Unit-cost threshold reduction from Hamiltonian cycle, n>=3, always-correct root, uniform bounds 1/n, budget n. Compare prior graph-based hardness. | Documented analytic; originality not audited |
| T5 | Block additivity | Connected undirected graphs; cut weights decompose over blocks. Historical script 120 cases, stdout unavailable here. | Documented analytic; code preserved, rerun pending |
| T6 | Cycle min(D−M,D/2) | Nonnegative upper-bound costs; pair-cut constraints. Historical script 120 cases. | Documented analytic; code preserved, rerun pending |
| T7 | Linear-time cactus certificate | Evaluate formula on bridge/cycle blocks, standard decomposition. | Documented analytic |
| T8 | Unit-cost cactus selection | Require connected spanning support; tree base plus top cycle gains subject to budget. Historical 90 comparisons in code. | Documented analytic; code preserved, rerun pending |
| T9 | Integer-cost cactus selection | Mandatory bridges and cycle alternatives; standard multiple-choice knapsack DP. 300 cases, max error zero vs exhaustive options (replayed). | Documented analytic; replayed computational |
| T10 | Multiple marginal error upper bounds | Always-correct virtual root; 200 multi-anchor comparisons, max archived error 7.22e-16. | Documented analytic; replayed computational |
| T11 | Unanchored disconnected component | Worst-case R=0 under upper-bound-only evidence; not a universal claim for extra equality evidence. | Documented analytic |
| T12 | Fixed weights continuous optimal allocation | Positive coefficients/costs, minimize weighted inverse sqrt penalty; 500 comparisons, mean ratio .834982 vs uniform. | Documented analytic; replayed computational |
| E-MILP | Exact additive edge budget MILP vs oracle | 36 cases, 954 affordable subsets, max error 1.67e-16; 15 positive. Not a competitive solver benchmark. | Replayed computational |
| E-scale | Sparse row-generation scalability | 12 runs (8–32 vertices), all solved; timings historical; NetworkX rerun pending. | Archived computational |
| E-CI | Hoeffding/CP coverage simulations | 1,000 initial trials then 18 configurations x 100; zero invalid final certificates in tests; 33 CP simultaneous failures of 1,800. Not proof of improved coverage. | Replayed computational |
| F08 | Synthetic fixtures | 8 scorer checks and 100 synthetic matrix tests; matched replay. | Replayed computational |
| F-pilot | Qwen pilot | 100 tasks, 8 histories, 800 responses. T4, pinned checkpoint. Only one model. | Archived real inference; raw preservation verified |
| F-audit | Scoring V1 & V2 | 143→61→8 unresolved; ARC A/R .805/.76; GSM .79/.58 strict. Retrospective manual numeric transcriptions; no independent human approval. | Replayed computational, provisional labels |
| F08P | Complete confidence certificate zero | Star/cycle/complete all zero after simultaneous correction; direct lower .640344/.453989. | Negative result; replayed |
| F09/14 | Fixed cycle joint loss, splits, equal-call simulation | 200 overlapping splits and 500 empirical resamples per dataset: all structural zero; direct positive. Clip identity is exact at task level. | Negative result; replayed |
| F15-interval | Exact empirical moment LP intervals | Anchor+disagreement: ARC [.70,.82], GSM [.36,.68]; richer pairwise moments ARC [.76,.76], GSM [.56,.64]; prefix hybrid results archived. Classical atom LP; not CI or universally identifiable. | Replayed computational |
| F15-cost | Approximate expected-token allocation | 500 resamples per dataset, structural zero; direct ~.638/.453. Not independent model calls or realized-token matching. | Negative result; replayed |
| Shared cost | Vertex activation / shared cost extension | Analytic model only; not implemented or experimentally tested. | Open |
| Confirmatory evidence | Three models, ~500 new tasks per dataset, independent semantic and scoring audit | Proposed in protocol only. 1,000 extra tasks prepared but unrun. | Open |
| Original contribution | Specific new evidence-limited theorem/algorithm, strong comparison with prior art and deployable actual-cost baselines | No comprehensive originality audit; generic atom LP and graph techniques already established. | Open / HOLD |

## Claims that must not enter a submission as established

- The model understands the question or exhibits cognitive capabilities solely because it succeeds under all histories.
- The graph selection algorithm beats direct paired evaluation, or saves inference cost by omitting pairwise computations that are free once labels exist.
- All histories are independently checked semantic paraphrases or naturally generated dialogue turns.
- The graph bounds are new general-purpose Boolean probability bounds; exact moment LP is new; any NP-hardness of union-probability bounding is new.
- The pilot is confirmatory, multi-model, or externally validated. The preplanned larger campaign was not executed.
- Strict lower certainty about actual correctness follows from provisional scorer labels or optimistic label imputation.
- A large sample automatically rescues a vacuous plug-in bound. It only reduces sampling uncertainty under the maintained evidence model.
