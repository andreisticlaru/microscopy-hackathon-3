# Final results: B0, B2, B3 (harness v3.0.0, NVIDIA A100-SXM4-40GB)

Made by `scripts/final_results.py` from `results/colab_a100/` (B0 summary, B2/B3 logbooks). All scores are on the **20 validation images** of `data/splits/split_v2.json`; the one test scoring was not run. Same GPU for all three tracks, 8 minutes of training per run. No B1 (no time). Numbers in `final_results.json`. Earlier runs (v1.2.0 on Colab L4, v1.2.1 on the hub V100) next to these: [`all_runs.md`](all_runs.md).

## 1. Accuracy (validation, 20 images)

B0 is the mean ± std of 3 seeds. B2 and B3 are the best kept configuration of each track, one seed each.

| | B0 baseline (3 seeds) | B2 single LLM | B3 LLM per role |
|---|---|---|---|
| IoU martensite | 0.8080 ± 0.0043 | 0.8157 | 0.8135 |
| IoU ferrite | 0.9183 ± 0.0018 | 0.9219 | 0.9202 |
| mIoU | 0.8631 ± 0.0031 | 0.8688 | 0.8668 |
| precision martensite | 0.893 ± 0.002 | 0.899 | 0.892 |
| recall martensite | 0.895 ± 0.004 | 0.898 | 0.903 |
| precision ferrite | 0.958 ± 0.002 | 0.959 | 0.961 |
| recall ferrite | 0.957 ± 0.001 | 0.960 | 0.956 |
| martensite fraction error, signed (pp) | +0.06 ± 0.10 | -0.04 | +0.35 |
| martensite fraction error, mean abs (pp) | 1.43 ± 0.06 | 1.26 | 1.28 |
| error rate within 2 px of a boundary | 0.285 ± 0.000 | 0.279 | 0.276 |
| error rate elsewhere | 0.024 ± 0.002 | 0.022 | 0.024 |
| small martensite regions missed (of 213) | 78 ± 9 | 88 | 86 |
| false martensite regions | 177 ± 28 | 138 | 144 |
| Δ IoU martensite vs B0 mean | – | +0.0077 | +0.0054 |
| best configuration | U-Net, resnet34, ce+dice, flips, crop 512, lr 3e-4 | augment=flips+brightness+scale, crop=256 | crop=256 |

## 2. Effort and resources (whole track)

| | B2 single LLM | B3 LLM per role |
|---|---|---|
| tries / kept / failed | 4 / 1 / 0 | 4 / 1 / 0 |
| researcher time during the run (min) | 0 | 0 |
| GPU time (h) | 0.53 | 0.53 |
| total run time (h) | 0.76 | 0.74 |
| LLM calls (errors) | 34 (0) | 41 (0) |
| tokens in / out | 549,991 / 20,523 | 607,939 / 24,325 |
| LLM time (s) | 225 | 226 |
| LLM cost (USD) | $2.61 | $2.06 |
| calls per model | opus-5-5 34 | sonnet-5-5 28, opus-5-5 11, haiku-5-5 2 |
| literature, research phase: searches / reads | 3 / 5 | 1 / 1 |
| literature, during tries: searches / reads | 1 / 2 | 2 / 2 |
| evidence records (quotes checked against the paper) | 5 | 12 |

B0: 3 runs × 8 min on the same GPU, no LLM. Setup effort (building the harness and tools) was not timed and is reported separately in the summary.

## 3a. B2: every try

| try | change in this try (on top of the kept configuration) | IoU martensite | Δ vs B0 mean | fraction MAE (pp) | decision | LLM calls | cost |
|---|---|---|---|---|---|---|---|
| 1 | augment=flips+brightness+scale | 0.8115 | +0.0035 | 1.27 | revert | 13 | $0.96 |
| 2 | augment=flips+brightness+scale, arch=unetplusplus | 0.8096 | +0.0016 | 1.34 | revert | 12 | $0.87 |
| 3 | augment=flips+brightness+scale, crop=256 | 0.8157 | +0.0077 | 1.26 | keep | 3 | $0.25 |
| 4 | lr=0.001 | 0.8176 | +0.0096 | 1.43 | revert | 6 | $0.54 |

## 3b. B3: every try

| try | change in this try (on top of the kept configuration) | IoU martensite | Δ vs B0 mean | fraction MAE (pp) | decision | LLM calls | cost |
|---|---|---|---|---|---|---|---|
| 1 | arch=unetplusplus | 0.8002 | -0.0078 | 1.46 | revert | 20 | $0.72 |
| 2 | augment=flips+brightness | 0.8053 | -0.0027 | 1.65 | revert | 9 | $0.46 |
| 3 | lr=0.001 | 0.8054 | -0.0027 | 1.41 | revert | 6 | $0.42 |
| 4 | crop=256 | 0.8135 | +0.0054 | 1.28 | keep | 6 | $0.45 |

B3 model per role: researcher: claude-sonnet-5-5 ×12, main: claude-opus-5-5 ×11, critic: claude-sonnet-5-5 ×16, analyst: claude-haiku-5-5 ×2

## 4. How to read this

- B0 seed std on this GPU is 0.0043; the harness's noise band for a single run is about 2× that. Both kept gains are inside it, so they are **not proven**; each agent says so in its final note and asks for 2 more seeds.
- Keep rule (`keep_change()` in `src/mh3/config.py`): +0.005 martensite IoU over the B0 mean (first kept) or the best kept try, fraction MAE at most 0.5 pp worse. B2 try 4 (lr 1e-3 on top of try 3) has the highest IoU observed, 0.8176, but gained only +0.0019 over kept try 3, so it was reverted as the rule says.
- Both tracks, with separate memories, ended on the same change (crop 256), which is some evidence that it is real.
- Scores from other GPUs (V100 hub, L4) are not comparable to these; see `docs/submission-data.md`.
- Raw records: `results/colab_a100/logbook/`, `agent_traces/`, `agent_memory/`, `literature/`, `runs/`.
- `error_maps/`: error maps of the kept runs for the hardest field (85) and a typical one (101). All 20 maps per run are in the run folders locally (gitignored).
