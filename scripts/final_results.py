"""Final B0/B2/B3 comparison on the validation set (T12; R11 to R15).

    python scripts/final_results.py                 # reads results/colab_a100, writes results/final/

Reads the B0 summary and the B2/B3 logbooks of one platform folder and writes
results/final/README.md (the tables) and results/final/final_results.json (the same numbers).
Validation scores only: the one test scoring (scripts/final_test.py, make_results.py) was not run.
"""

import argparse
import json
import os
from collections import Counter

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACC = [  # (key, label, format)
    ("iou_martensite", "IoU martensite", ".4f"),
    ("iou_ferrite", "IoU ferrite", ".4f"),
    ("miou", "mIoU", ".4f"),
    ("precision_martensite", "precision martensite", ".3f"),
    ("recall_martensite", "recall martensite", ".3f"),
    ("precision_ferrite", "precision ferrite", ".3f"),
    ("recall_ferrite", "recall ferrite", ".3f"),
    ("frac_err_pp", "martensite fraction error, signed (pp)", "+.2f"),
    ("frac_mae_pp", "martensite fraction error, mean abs (pp)", ".2f"),
    ("boundary_err_rate", "error rate within 2 px of a boundary", ".3f"),
    ("interior_err_rate", "error rate elsewhere", ".3f"),
    ("small_regions_missed", "small martensite regions missed (of 213)", ".0f"),
    ("false_regions", "false martensite regions", ".0f"),
]


def track_summary(rows):
    best = next((r for r in reversed(rows) if r["decision"] == "keep"), None)
    calls = [c for r in rows for c in r["llm"]["per_call"]]
    s = lambda f: sum(f(r) for r in rows)  # noqa: E731
    return {
        "tries": len(rows),
        "kept": sum(r["decision"] == "keep" for r in rows),
        "failed": sum(r["status"] != "ok" for r in rows),
        "best_try": best and best["try"],
        "best_change": best and best["config"],
        "best_val": best and best["val"],
        "gpu_hours": s(lambda r: r["gpu_seconds"]) / 3600,
        "wall_hours": s(lambda r: r["wall_seconds"]) / 3600,
        "human_minutes": s(lambda r: r["human_minutes"]),
        "llm_calls": s(lambda r: r["llm"]["calls"]),
        "llm_errors": s(lambda r: r["llm"]["errors"]),
        "tokens_in": s(lambda r: r["llm"]["tokens_in"]),
        "tokens_out": s(lambda r: r["llm"]["tokens_out"]),
        "llm_seconds": s(lambda r: r["llm"]["seconds"]),
        "cost_usd": s(lambda r: r["llm"]["cost_usd"]),
        "calls_by_model": dict(Counter(c["model"] for c in calls)),
        "calls_by_role_model": dict(Counter(f'{c["role"]}: {c["model"]}' for c in calls)),
    }


def literature(results, track):
    """Counts from the literature call log; try 0 is the research phase before try 1."""
    calls = read_jsonl(os.path.join(results, "literature", f"{track}.jsonl"))
    n = lambda tool, phase: sum(c["tool"] == tool and (c["try"] == 0) == phase for c in calls)  # noqa: E731
    return {"research_phase": {"searches": n("search_papers", True), "reads": n("read_paper", True)},
            "tries": {"searches": n("search_papers", False), "reads": n("read_paper", False)},
            "evidence_records": len(read_jsonl(os.path.join(results, "literature", f"{track}_evidence.jsonl")))}


def read_jsonl(path):
    return [json.loads(line) for line in open(path, encoding="utf-8")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", default=os.path.join(REPO, "results", "colab_a100"))
    ap.add_argument("--out", default=os.path.join(REPO, "results", "final"))
    a = ap.parse_args(argv)

    b0 = json.load(open(os.path.join(a.results, "b0_summary.json"), encoding="utf-8"))
    logs = {t: read_jsonl(os.path.join(a.results, "logbook", f"{t}.jsonl")) for t in ("B2", "B3")}
    tracks = {t: {**track_summary(rows), "literature": literature(a.results, t)} for t, rows in logs.items()}
    ref = b0["iou_martensite"]["mean"]
    assert all(v["best_val"] for v in tracks.values()), "a track kept no change"

    os.makedirs(a.out, exist_ok=True)
    json.dump({"platform": b0["device"], "B0": b0, **tracks}, open(os.path.join(a.out, "final_results.json"), "w"), indent=2)

    L = [f"# Final results: B0, B2, B3 (harness v3.0.0, {b0['device']})", "",
         "Made by `scripts/final_results.py` from `results/colab_a100/` (B0 summary, B2/B3 logbooks). "
         "All scores are on the **20 validation images** of `data/splits/split_v2.json`; the one test scoring was not run. "
         "Same GPU for all three tracks, 8 minutes of training per run. No B1 (no time). Numbers in `final_results.json`.", "",
         "## 1. Accuracy (validation, 20 images)", "",
         f"B0 is the mean ± std of 3 seeds. B2 and B3 are the best kept configuration of each track, one seed each.", "",
         "| | B0 baseline (3 seeds) | B2 single LLM | B3 LLM per role |", "|---|---|---|---|"]
    for k, lab, f in ACC:
        cells = [f"{b0[k]['mean']:{f}} ± {b0[k]['std']:{f.lstrip('+')}}"] + [f"{tracks[t]['best_val'][k]:{f}}" for t in tracks]
        L.append(f"| {lab} | " + " | ".join(cells) + " |")
    L.append("| Δ IoU martensite vs B0 mean | – | " + " | ".join(f"{tracks[t]['best_val']['iou_martensite'] - ref:+.4f}" for t in tracks) + " |")
    L.append("| best configuration | U-Net, resnet34, ce+dice, flips, crop 512, lr 3e-4 | "
             + " | ".join(", ".join(f"{k}={v}" for k, v in tracks[t]["best_change"].items() if v != b0_default(k)) for t in tracks) + " |")

    L += ["", "## 2. Effort and resources (whole track)", "",
          "| | B2 single LLM | B3 LLM per role |", "|---|---|---|"]
    rows = [("tries / kept / failed", lambda v: f"{v['tries']} / {v['kept']} / {v['failed']}"),
            ("researcher time during the run (min)", lambda v: f"{v['human_minutes']}"),
            ("GPU time (h)", lambda v: f"{v['gpu_hours']:.2f}"),
            ("total run time (h)", lambda v: f"{v['wall_hours']:.2f}"),
            ("LLM calls (errors)", lambda v: f"{v['llm_calls']} ({v['llm_errors']})"),
            ("tokens in / out", lambda v: f"{v['tokens_in']:,} / {v['tokens_out']:,}"),
            ("LLM time (s)", lambda v: f"{v['llm_seconds']:.0f}"),
            ("LLM cost (USD)", lambda v: f"${v['cost_usd']:.2f}"),
            ("calls per model", lambda v: ", ".join(f"{m.replace('claude-', '')} {n}" for m, n in v["calls_by_model"].items())),
            ("literature, research phase: searches / reads", lambda v: "{searches} / {reads}".format(**v["literature"]["research_phase"])),
            ("literature, during tries: searches / reads", lambda v: "{searches} / {reads}".format(**v["literature"]["tries"])),
            ("evidence records (quotes checked against the paper)", lambda v: str(v["literature"]["evidence_records"]))]
    L += [f"| {lab} | " + " | ".join(f(tracks[t]) for t in tracks) + " |" for lab, f in rows]
    L += ["", f"B0: 3 runs × 8 min on the same GPU, no LLM. Setup effort (building the harness and tools) was not timed and is reported separately in the summary.", ""]

    for t, rs in logs.items():
        L += [f"## 3{'ab'[t == 'B3']}. {t}: every try", "",
              "| try | change in this try (on top of the kept configuration) | IoU martensite | Δ vs B0 mean | fraction MAE (pp) | decision | LLM calls | cost |",
              "|---|---|---|---|---|---|---|---|"]
        for r in rs:
            ch = ", ".join(f"{k}={v}" for k, v in r["change"].items())
            L.append(f"| {r['try']} | {ch} | {r['val']['iou_martensite']:.4f} | {r['val']['iou_martensite'] - ref:+.4f} | "
                     f"{r['val']['frac_mae_pp']:.2f} | {r['decision']} | {r['llm']['calls']} | ${r['llm']['cost_usd']:.2f} |")
        L.append("")
    L += ["B3 model per role: " + ", ".join(f"{k} ×{n}" for k, n in tracks["B3"]["calls_by_role_model"].items()), "",
          "## 4. How to read this", "",
          f"- B0 seed std on this GPU is {b0['iou_martensite']['std']:.4f}; the harness's noise band for a single run is about 2× that. "
          "Both kept gains are inside it, so they are **not proven**; each agent says so in its final note and asks for 2 more seeds.",
          "- Keep rule (`keep_change()` in `src/mh3/config.py`): +0.005 martensite IoU over the B0 mean (first kept) or the best kept try, "
          "fraction MAE at most 0.5 pp worse. B2 try 4 (lr 1e-3 on top of try 3) has the highest IoU observed, 0.8176, "
          "but gained only +0.0019 over kept try 3, so it was reverted as the rule says.",
          "- Both tracks, with separate memories, ended on the same change (crop 256), which is some evidence that it is real.",
          "- Scores from other GPUs (V100 hub, L4) are not comparable to these; see `docs/submission-data.md`.",
          "- Raw records: `results/colab_a100/logbook/`, `agent_traces/`, `agent_memory/`, `literature/`, `runs/`.",
          "- `error_maps/`: error maps of the kept runs for the hardest field (85) and a typical one (101). "
          "All 20 maps per run are in the run folders locally (gitignored).", ""]
    open(os.path.join(a.out, "README.md"), "w", encoding="utf-8").write("\n".join(L))
    print("wrote", a.out)


def b0_default(k):
    return {"arch": "unet", "encoder": "resnet34", "loss": "ce+dice", "martensite_weight": 1,
            "augment": "flips", "crop": 512, "lr": 0.0003, "postprocess": "none"}.get(k)


if __name__ == "__main__":
    main()
