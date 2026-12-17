# Results

One folder per split, because scores from different splits can't be compared. Each has the hub's layout (`MH3_RESULTS`): `logbook/<track>.jsonl`, `runs/<run_id>/` (config, scores, training log; weights and prediction images stay on the hub) and `<track>_summary.json`.

| Folder | Split | Status |
|---|---|---|
| [`split_v2/`](split_v2/) | `data/splits/split_v2.json`, overlapping fields kept in one split | **current: use these numbers** |
| [`split_v1/`](split_v1/) | `data/splits/split_v1.json`, 2 val fields overlapped with train (58↔146, 26↔147) | superseded, kept for the record |

## B0, 3 seeds on the V100 (8 min each, 20 val images)

| | split_v1 | **split_v2** |
|---|---|---|
| martensite IoU | 0.800 ± 0.003 | **0.803 ± 0.001** |
| ferrite IoU | 0.922 ± 0.001 | 0.916 ± 0.001 |
| mIoU | 0.861 ± 0.002 | 0.860 ± 0.001 |
| martensite fraction error, mean abs | 1.29 ± 0.10 pp | **1.41 ± 0.20 pp** |
| martensite fraction error, signed | +0.49 ± 0.19 pp | −0.05 ± 0.09 pp |

Removing the train/val overlap changed little: 4 of the 20 val fields differ between the splits, and the differences are of the size that val composition alone explains. Scored with the stand-in metrics in `src/mh3/_stubs.py`; rescore with T2's `metrics.py` once it is on `dev` (the predictions are on the hub).
