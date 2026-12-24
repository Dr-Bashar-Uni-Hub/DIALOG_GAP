# FS04: Scientific decision and freeze (24 December 2026)

| Contribution | Decision | Why | Where it goes |
|---|---|---|---|
| Original theorems from Stage D/E (T1–T12) | **NO GO** | Known results or variants: cut cone, Held–Karp (re-verified, max error 0), Hunter, Hailperin, standard DP, Lagrangian allocation, graph union-bound hardness. Certificates were structurally zero on real data. | Not in the paper. Kept in the repository as historical evidence. |
| Marginal-only (Fréchet–Bonferroni) bound: vacuous in 8 of 10 cells | **LIMITED GO** | Classical and sharp. Shows that per-framing accuracy tables cannot certify reliability, which sharpens the contrast with multi-prompt evaluation. | One paragraph in Section 3, plus a supplementary table with the pairwise-LP intervals |
| Certificate-driven condition selection (Stage D/E) | **NO GO** | Inapplicable: zero guarantee with any unobserved framing (T11) | Not in the paper |
| Budgeted audits: greedy or ranked subset selection | **LIMITED GO** | Pre-specified criterion met narrowly (6 of 10 cells). Greedy is no better than simple ranking. F0 plus 4 framings catches a median 87% of fragile answers at 38% of the cost; transfer fails for model-specific failures. | Short subsection in Section 9 plus a supplementary table, presented as practical guidance using standard methods |
| Adaptive stop-at-first-failure | **LIMITED GO** | Classical. Quantifies why certifying robustness still costs 10.5–12.1 of 13 generations for reliable models. | One sentence plus the table column |
| Robustness: unresolved concentration and label-rule sensitivity | **GO** | Corrects two manuscript statements: verdict stability, and the meaning of Qwen3.5's pushback drop | Section 7 and Section 8 revisions; deviation register in the supplement |

**Title.** No stronger methodological contribution emerged, so the empirical title stands: *Accurate on Average, Fragile in Conversation: A Single-GPU Audit of Cross-History Reliability in Open-Weight Large Language Models*.

**Freeze.** The investigation stage is closed. SHA-256 of the frozen result files is listed in `FREEZE_SHA256.txt`. No further analyses will be added before submission. Any later change must be logged with its reason.
