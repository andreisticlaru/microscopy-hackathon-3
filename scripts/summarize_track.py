"""Mean and standard deviation of every score over a track's successful runs (T4).

    python scripts/summarize_track.py --track B0      # -> results/b0_summary.json

The standard deviation is our noise level: in the report, a difference smaller
than 2x B0's standard deviation is "within noise" (plan T4).
"""

import argparse
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from mh3._deps import read_rows  # noqa: E402
from mh3.config import KEEP_MIN_IOU_GAIN  # noqa: E402

# Printed first; every other numeric score that all rows have is summarised too.
KEYS = ("iou_martensite", "iou_ferrite", "miou", "precision_martensite",
        "recall_martensite", "frac_err_pp", "frac_mae_pp")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", default="B0")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    rows = [r for r in read_rows(args.track) if r.get("status") == "ok" and r.get("val")]
    if not rows:
        sys.exit(f"no successful rows in results/logbook/{args.track}.jsonl")
    summary = {"track": args.track, "n_runs": len(rows),
               "seeds": [r.get("seed") for r in rows], "run_ids": [r["run_id"] for r in rows],
               "gpu_seconds_mean": statistics.mean(r["gpu_seconds"] for r in rows)}
    extra = sorted(k for k in rows[0]["val"] if k not in KEYS and k != "n_images"
                   and all(isinstance(r["val"].get(k), (int, float)) for r in rows))
    for k in KEYS + tuple(extra):
        vals = [r["val"][k] for r in rows]
        summary[k] = {"mean": statistics.mean(vals),
                      "std": statistics.stdev(vals) if len(vals) > 1 else 0.0}
    out = args.out or os.path.join(os.environ.get("MH3_RESULTS", "results"),
                                   f"{args.track.lower()}_summary.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(summary, fh, indent=2)
    print(f"{args.track}: {len(rows)} runs")
    for k in KEYS:
        print(f"  {k:<22} {summary[k]['mean']:.4f} +/- {summary[k]['std']:.4f}")
    noise = 2 * summary["iou_martensite"]["std"]
    if extra:
        print(f"  (+ {len(extra)} more scores in the summary file)")
    print(f"2 x std of martensite IoU = {noise:.4f}  (keep threshold in config.py: {KEEP_MIN_IOU_GAIN})")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
