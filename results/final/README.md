# Final results: B0, B2, B3 (harness v3.0.0, NVIDIA A100-SXM4-40GB)

Made by `scripts/final_results.py` from `results/colab_a100/` (B0 summary, B2/B3 logbooks). All scores are on the **20 validation images** of `data/splits/split_v2.json`; the one test scoring was not run. Same GPU for all three tracks, 8 minutes of training per run. The agent runs and the seed check were made on 18 and 19 Dec, after the hand-in deadline. No B1 (no time). Numbers in `final_results.json`. Earlier runs (v1.2.0 on Colab L4, v1.2.1 on the hub V100) next to these: [`all_runs.md`](all_runs.md).

## 1. Accuracy (validation, 20 images)

B0 is the mean ± std of 3 seeds. The other columns are the last kept configuration of each run, one seed each. B3 ran twice with the same code and settings, so both runs are shown.

| | B0 baseline (3 seeds) | B2 single LLM | B3 LLM per role, run 1 | B3 LLM per role, run 2 |
|---|---|---|---|---|
| IoU martensite | 0.8080 ± 0.0043 | 0.8157 | 0.8135 | 0.8165 |
| IoU ferrite | 0.9183 ± 0.0018 | 0.9219 | 0.9202 | 0.9218 |
| mIoU | 0.8631 ± 0.0031 | 0.8688 | 0.8668 | 0.8692 |
| precision martensite | 0.893 ± 0.002 | 0.899 | 0.892 | 0.896 |
| recall martensite | 0.895 ± 0.004 | 0.898 | 0.903 | 0.902 |
| precision ferrite | 0.958 ± 0.002 | 0.959 | 0.961 | 0.961 |
| recall ferrite | 0.957 ± 0.001 | 0.960 | 0.956 | 0.958 |
| martensite fraction error, signed (pp) | +0.06 ± 0.10 | -0.04 | +0.35 | +0.22 |
| martensite fraction error, mean abs (pp) | 1.43 ± 0.06 | 1.26 | 1.28 | 1.24 |
| error rate within 2 px of a boundary | 0.285 ± 0.000 | 0.279 | 0.276 | 0.270 |
| error rate elsewhere | 0.024 ± 0.002 | 0.022 | 0.024 | 0.024 |
| small martensite regions missed (of 213) | 78 ± 9 | 88 | 86 | 86 |
| false martensite regions | 177 ± 28 | 138 | 144 | 133 |
| Δ IoU martensite vs B0 mean | – | +0.0077 | +0.0054 | +0.0085 |
| best configuration | U-Net, resnet34, ce+dice, flips, crop 512, lr 3e-4 | augment=flips+brightness+scale, crop=256 | crop=256 | crop=256, lr=0.001, postprocess=closing |

## 2. Effort and resources (whole track)

| | B2 single LLM | B3 LLM per role, run 1 | B3 LLM per role, run 2 |
|---|---|---|---|
| tries / kept / failed | 4 / 1 / 0 | 4 / 1 / 0 | 4 / 1 / 0 |
| researcher time during the run (min) | 0 | 0 | 0 |
| GPU time (h) | 0.53 | 0.53 | 0.53 |
| total run time (h) | 0.76 | 0.74 | 0.70 |
| LLM calls in the logbook (errors) | 34 (0) | 41 (0) | 47 (0) |
| tokens in / out | 549,991 / 20,523 | 607,939 / 24,325 | 706,481 / 27,259 |
| LLM time (s) | 225 | 226 | 247 |
| LLM cost in the logbook (USD) | $2.61 | $2.06 | $2.36 |
| closing calls after try 4, in no logbook row | 2, $0.33 | 2, $0.36 | 2, $0.38 |
| **LLM cost of the whole run (USD)** | **$2.94** | **$2.43** | **$2.73** |
| calls per model | opus-5-5 34 | sonnet-5-5 28, opus-5-5 11, haiku-5-5 2 | sonnet-5-5 33, opus-5-5 12, haiku-5-5 2 |
| literature, research phase: searches / reads | 3 / 5 | 1 / 1 | 1 / 1 |
| literature, during tries: searches / reads | 1 / 2 | 2 / 2 | 3 / 3 |
| evidence records (quotes checked against the paper) | 5 | 12 | 11 |

B0: 3 runs × 8 min on the same GPU, no LLM. Setup effort (building the harness and tools) was not timed.

## 3a. B2: every try

| try | change in this try (on top of the kept configuration) | IoU martensite | Δ vs B0 mean | fraction MAE (pp) | decision | LLM calls | cost |
|---|---|---|---|---|---|---|---|
| 1 | augment=flips+brightness+scale | 0.8115 | +0.0035 | 1.27 | revert | 13 | $0.96 |
| 2 | augment=flips+brightness+scale, arch=unetplusplus | 0.8096 | +0.0016 | 1.34 | revert | 12 | $0.87 |
| 3 | augment=flips+brightness+scale, crop=256 | 0.8157 | +0.0077 | 1.26 | keep | 3 | $0.25 |
| 4 | lr=0.001 | 0.8176 | +0.0096 | 1.43 | revert | 6 | $0.54 |

## 3b. B3 run 1: every try

| try | change in this try (on top of the kept configuration) | IoU martensite | Δ vs B0 mean | fraction MAE (pp) | decision | LLM calls | cost |
|---|---|---|---|---|---|---|---|
| 1 | arch=unetplusplus | 0.8002 | -0.0078 | 1.46 | revert | 20 | $0.72 |
| 2 | augment=flips+brightness | 0.8053 | -0.0027 | 1.65 | revert | 9 | $0.46 |
| 3 | lr=0.001 | 0.8054 | -0.0027 | 1.41 | revert | 6 | $0.42 |
| 4 | crop=256 | 0.8135 | +0.0054 | 1.28 | keep | 6 | $0.45 |

## 3c. B3 run 2: every try

| try | change in this try (on top of the kept configuration) | IoU martensite | Δ vs B0 mean | fraction MAE (pp) | decision | LLM calls | cost |
|---|---|---|---|---|---|---|---|
| 1 | arch=unetplusplus | 0.8007 | -0.0073 | 1.24 | revert | 15 | $0.51 |
| 2 | augment=flips+brightness, lr=0.001 | 0.8037 | -0.0043 | 1.74 | revert | 14 | $0.64 |
| 3 | crop=256, postprocess=closing | 0.8083 | +0.0003 | 1.15 | revert | 12 | $0.71 |
| 4 | crop=256, postprocess=closing, lr=0.001 | 0.8165 | +0.0085 | 1.24 | keep | 6 | $0.49 |

B3 run 1, model per role: researcher: claude-sonnet-5-5 ×12, main: claude-opus-5-5 ×11, critic: claude-sonnet-5-5 ×16, analyst: claude-haiku-5-5 ×2

B3 run 2, model per role: researcher: claude-sonnet-5-5 ×17, main: claude-opus-5-5 ×12, critic: claude-sonnet-5-5 ×16, analyst: claude-haiku-5-5 ×2

## 4. Seed check: is the gain still there on other seeds?

Every agent try uses seed 0, so an agent could keep a change that is only lucky on that seed. After the runs we trained the kept configuration of **B3 run 2** again on seeds 1 and 2, same A100 type, same 8 minutes, and compared it with the B0 runs of the same seeds (`scripts/seed_check.py`, records in `results/colab_a100_seed_check/`).

| seed | B0 | kept configuration | Δ IoU martensite | fraction MAE, B0 → kept (pp) |
|---|---|---|---|---|
| 0 (the agent picked on this one, not counted) | 0.8116 | 0.8165 | +0.0049 | 1.49 → 1.24 |
| 1 | 0.8093 | 0.8106 | +0.0013 | 1.44 → 1.31 |
| 2 | 0.8032 | 0.8166 | +0.0134 | 1.37 → 1.67 |
| **mean of the 2 unseen seeds** | 0.8062 | 0.8136 | +0.0074 | 1.40 → 1.49 |

- Better than B0 on 2 of 2 unseen seeds, so the gain is **probably real, but small and not proven**. Two seeds are too few, and most of the mean comes from seed 2, where B0 was weak.
- The martensite fraction error did **not** improve: it is the same within the spread.
- The 20 images are the ones the agent selected on, so the numbers still lean in its favour.
- Only this one configuration was checked. The kept configurations of B2 and B3 run 1 have one seed each.

## 5. How to read this

- B0 seed std on this GPU is 0.0043; the harness's noise band for a single run is about 2× that. All three kept gains on seed 0 are inside it, so a single run proves nothing; the agents say so in their final notes.
- Keep rule (`keep_change()` in `src/mh3/config.py`): +0.005 martensite IoU over the B0 mean (first kept) or the best kept try, fraction MAE at most 0.5 pp worse. B2 try 4 (lr 1e-3 on top of try 3) has the highest IoU observed, 0.8176, but gained only +0.0019 over kept try 3, so it was reverted as the rule says.
- All three runs, with separate memories, ended with crop 256 in the kept configuration.
- Whether the agents improved the model at all: see "Did the agents improve the model?" in [`all_runs.md`](all_runs.md).
- Scores from other GPUs (V100 hub, L4) are not comparable to these; each is shown against its own B0 in [`all_runs.md`](all_runs.md).
- Raw records: `logbook/`, `agent_traces/`, `agent_memory/`, `literature/` and `runs/` in `results/colab_a100/` (B2, B3 run 1) and `results/colab_a100_b3_run2/` (B3 run 2).
- `error_maps/`: error maps of the kept tries of B2 and B3 run 1 for the hardest field (85) and a typical one (101). All 20 maps per run are in the run folders locally (gitignored).
