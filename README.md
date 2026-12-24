# DIALOG-GAP-DG2

Reproducibility repository for the manuscript **"Accurate on Average, Fragile in Conversation: A Single-GPU Audit of Cross-History Reliability in Open-Weight Large Language Models"** (Bashar ALHAJAHMAD, Department of Computer Engineering, Siirt University, Siirt, Türkiye; bashar.ahmad@siirt.edu.tr; ORCID https://orcid.org/0009-0009-3455-7206; submitted to *Cluster Computing*, special issue "Dialog Agents Between Promise and Reality").

The study measures how much single-prompt accuracy overstates reliability across 13 conversational framings that add no task information. It covers 115,000 generations from five open-weight 7–9B models on 1,000 GSM8K and ARC-Challenge tasks, all produced on one NVIDIA L4 GPU.

## Contents
| Folder | What it holds |
|---|---|
| `protocol/` | Frozen protocol dg2-1.0 (18 Dec 2026), CHANGELOG, Addenda 1–3, deviation register, replication run log |
| `kit/` | Frozen module `dg2.py` (design, generation driver, scorer, analysis), task files, model list, `MANIFEST.json` (SHA-256) |
| `notebooks/` | Colab notebooks: 01 generate, 02 score and annotate, 03 analysis |
| `launchers/` | Cells used for Addendum 1 and for the replication (v1 → v3, with the reason for each change in `protocol/ADDENDUM_3_RUN_LOG.md`) |
| `data/main/` | Scored outputs of the main study (63,000 rows, prompts and responses included), quality report, per-model run metadata and summaries |
| `data/replication/` | Scored outputs of the replication (46,000 rows), quality report, run metadata and summaries |
| `annotation/` | AI-judge sheets (Gemini, ChatGPT) with key, blinded human sheet (200 items) with key and labels, comparison tables |
| `analysis/main/` | Primary and sensitivity analyses of the main study and their JSON results |
| `analysis/replication/` | Replication analysis against the Addendum 3 criteria |
| `analysis/investigation/` | Final investigation phase FS01–FS04: classical bounds, budgeted audits, robustness, decision and freeze hashes |
| `math/` | FS01 report, Held–Karp equivalence check, historical Stage D/E evidence (kept as a record; no claim of originality) |
| `figures/` | Figure scripts; submitted figures in `figures/v2/` (600 dpi PNG and vector PDF, no embedded titles), earlier versions kept at top level; equation sources in `figures/equations/` |
| `tests/` | Scorer unit tests, pilot regression test and fake-backend dry runs |
| `environment/` | Software versions and hardware |
| `manuscript/` | Final manuscript, supplementary material and cover letter (Word, Markdown sources, build and number-check scripts); the previous version is kept in `manuscript/previous_v1/` |

## Reproduce the analyses (CPU only, about 20 minutes)
Run every command from the repository root.
```bash
python -m pip install -r environment/requirements.txt
python analysis/main/final_analysis.py              # main study, four labelling rules
python analysis/replication/analyse_replication.py  # replication endpoints
python analysis/replication/extras.py               # Holm-adjusted comparisons, token counts
python analysis/investigation/fs01/pairwise_lp.py   # marginal and pairwise bounds (several minutes)
python analysis/investigation/fs02/fs02_selection.py
python analysis/investigation/fs03/fs03_robustness.py
python figures/make_figures_v2.py                   # submitted figures (figures/v2/)
python manuscript/verify_numbers_final.py           # 39 checks of manuscript numbers against the archived JSON
```
Rerunning `analyse_replication.py` and `fs03_robustness.py` from a fresh copy reproduced the archived JSON byte for byte (checked 24 Dec 2026). Bootstrap seeds are fixed in the code.

## Regenerate the outputs (GPU)
1. Put `kit/` in Google Drive as `MyDrive/DG2/DG2_kit/` (or zip it as `DG2_kit.zip`, as notebook 01 expects).
2. In Colab, select an L4 GPU and add a Hugging Face token as the secret `HF_TOKEN`. Llama and Mistral need their licences to be accepted.
3. Run `notebooks/01_generate.ipynb` once per model (set `MODEL_ID` in the settings cell), then `02_score_and_annotate.ipynb` and `03_analysis.ipynb`.
4. For the replication, paste `launchers/replication_v3_resume.py` into a cell and run it.

Generation is resumable: rerunning a cell continues from the saved JSONL. Greedy outputs are not bitwise reproducible across batches; in the study, labels agreed for 197–199 of 200 rerun prompts per model.

## Not in this repository
- **Raw per-stage JSONL files** (`runs/<model>/stage1.jsonl`, `stage2.jsonl`, `repro.jsonl`, `addendum1.jsonl`). Their content is contained in the scored files, which keep every prompt and response. They remain on the author's Google Drive and are to be added before public archiving.
- **Addendum 1 outputs for the three 2024 models.** These are in `DG2_addendum1_results.zip` on the author's Drive. Their summary is in `analysis/main/addendum1_summary_from_colab.txt`. It is to be added before public archiving.
- **Aborted fallback runs** (`runs_aborted/`). They were excluded from all analyses, as explained in the run log.

## Licences
- **Code:** MIT (`LICENSE`).
- **Data and annotations:** CC BY-SA 4.0 (`DATA_LICENSE`). The outputs reproduce ARC-Challenge questions (CC BY-SA 4.0) and GSM8K questions (MIT). Share-alike is therefore required for the data.

## Citation and archiving
See `CITATION.cff`. `.zenodo.json` holds the metadata for a Zenodo release. The public GitHub URL and the Zenodo DOI will be added here, in `CITATION.cff` and in the manuscript's Data availability statement once the repository is published; no URL or DOI is claimed before then.

## Disclosure
Claude (Anthropic) assisted with study design, code, analysis and manuscript drafting; ChatGPT (OpenAI) was used to review the study plan and manuscript drafts. Two AI-judge annotation sheets were produced with Gemini and ChatGPT (see `annotation/`). The author directed the work and checked all outputs.
