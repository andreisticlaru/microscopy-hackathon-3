"""Does B3's kept configuration beat B0 on seeds the agent never saw? (A100, remote worker)

    python scripts/seed_check.py --results-dir <folder outside the repo>   # MH3_REMOTE_GPU and _TOKEN set

Trains the kept configuration of results/colab_a100_b3_run2 on seeds 1 and 2 and prints it next to the
A100 B0 runs of the same seeds. Seed 0 is the try the agent picked, so it is shown but not counted.
Finished seeds are in <results-dir>/seed_check.jsonl and are not trained again.
"""

import argparse
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))

from mh3.remote import remote_health, remote_runner  # noqa: E402

B0 = os.path.join(REPO, "results", "colab_a100", "b0_rows.jsonl")
KEPT = os.path.join(REPO, "results", "colab_a100_b3_run2", "logbook", "B3.jsonl")
SEEDS = (1, 2)


def read(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")] if os.path.exists(path) else []


def report(b0, kept, rows):
    """The table as text. b0 and rows map seed -> val; kept is the val of the agent's own seed-0 try."""
    out = ["seed  B0      kept    diff     fraction MAE B0 -> kept (pp)"]
    for s, v in [(0, kept), *sorted(rows.items())]:
        a, b = b0[s], v
        out.append(f"{s}     {a['iou_martensite']:.4f}  {b['iou_martensite']:.4f}  "
                   f"{b['iou_martensite'] - a['iou_martensite']:+.4f}  {a['frac_mae_pp']:.2f} -> {b['frac_mae_pp']:.2f}"
                   + ("   (picked by the agent, not counted)" if s == 0 else ""))
    d = [v["iou_martensite"] - b0[s]["iou_martensite"] for s, v in rows.items()]
    if d:
        out.append(f"new seeds: kept is better on {sum(x > 0 for x in d)} of {len(d)}, mean diff {sum(d) / len(d):+.4f}")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results-dir", required=True)
    a = ap.parse_args()
    b0 = {r["seed"]: r["val"] for r in read(B0)}
    kept = [r for r in read(KEPT) if r["decision"] == "keep"][-1]
    log = os.path.join(a.results_dir, "seed_check.jsonl")
    done = {r["seed"]: r["val"] for r in read(log)}
    print("configuration:", json.dumps(kept["config"]))

    if todo := [s for s in SEEDS if s not in done]:
        h = remote_health()
        print("worker:", h)
        if "A100" not in h["gpu"]:
            sys.exit(f"the B0 runs are from an A100, the worker has {h['gpu']}: scores would not be comparable")
        if h["busy"]:
            sys.exit("the worker is busy: one GPU job at a time")
        os.makedirs(a.results_dir, exist_ok=True)
        for s in todo:
            print(f"seed {s}: training, about 10 minutes ...", flush=True)
            r = remote_runner(kept["config"], "seedcheck", seed=s, idea="seed check of the kept B3 configuration",
                              actor="seed_check", results_dir=a.results_dir)
            if r.status != "ok":
                sys.exit(f"seed {s} failed: {r.error}\nRun this again: finished seeds are kept.")
            with open(log, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"seed": s, "run_id": r.run_id, "config": kept["config"], "val": r.val}) + "\n")
            done[s] = r.val
            print(f"seed {s}: martensite IoU {r.val['iou_martensite']:.4f}", flush=True)
    print("\n" + report(b0, kept["val"], done))


if __name__ == "__main__":
    main()
