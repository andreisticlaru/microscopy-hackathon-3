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
    where = {"B2": (a.results, "B2"), "B3 run 1": (a.results, "B3"), "B3 run 2": (a.results + "_b3_run2", "B3")}
    logs = {n: read_jsonl(os.path.join(d, "logbook", f"{t}.jsonl")) for n, (d, t) in where.items()}
    tracks = {n: {**track_summary(logs[n]), "literature": literature(d, t)} for n, (d, t) in where.items()}
    ref = b0["iou_martensite"]["mean"]
    assert all(v["best_val"] for v in tracks.values()), "a track kept no change"

    os.makedirs(a.out, exist_ok=True)
    json.dump({"platform": b0["device"], "B0": b0, **tracks}, open(os.path.join(a.out, "final_results.json"), "w"), indent=2)

    L = [f"# Final results: B0, B2, B3 (harness v3.0.0, {b0['device']})", "",
         "Made by `scripts/final_results.py` from `results/colab_a100/` (B0 summary, B2/B3 logbooks). "
         "All scores are on the **20 validation images** of `data/splits/split_v2.json`; the one test scoring was not run. "
         "Same GPU for all three tracks, 8 minutes of training per run. No B1 (no time). Numbers in `final_results.json`. "
         "Earlier runs (v1.2.0 on Colab L4, v1.2.1 on the hub V100) next to these: [`all_runs.md`](all_runs.md).", "",
         "## 1. Accuracy (validation, 20 images)", "",
         f"B0 is the mean ± std of 3 seeds. The other columns are the last kept configuration of each run, one seed each. B3 ran twice with the same code and settings, so both runs are shown.", "",
         "| | B0 baseline (3 seeds) | B2 single LLM | B3 LLM per role, run 1 | B3 LLM per role, run 2 |", "|---|---|---|---|---|"]
    for k, lab, f in ACC:
        cells = [f"{b0[k]['mean']:{f}} ± {b0[k]['std']:{f.lstrip('+')}}"] + [f"{tracks[t]['best_val'][k]:{f}}" for t in tracks]
        L.append(f"| {lab} | " + " | ".join(cells) + " |")
    L.append("| Δ IoU martensite vs B0 mean | – | " + " | ".join(f"{tracks[t]['best_val']['iou_martensite'] - ref:+.4f}" for t in tracks) + " |")
    L.append("| best configuration | U-Net, resnet34, ce+dice, flips, crop 512, lr 3e-4 | "
             + " | ".join(", ".join(f"{k}={v}" for k, v in tracks[t]["best_change"].items() if v != b0_default(k)) for t in tracks) + " |")

    L += ["", "## 2. Effort and resources (whole track)", "",
          "| | B2 single LLM | B3 LLM per role, run 1 | B3 LLM per role, run 2 |", "|---|---|---|---|"]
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

    for x, (t, rs) in zip("abc", logs.items()):
        L += [f"## 3{x}. {t}: every try", "",
              "| try | change in this try (on top of the kept configuration) | IoU martensite | Δ vs B0 mean | fraction MAE (pp) | decision | LLM calls | cost |",
              "|---|---|---|---|---|---|---|---|"]
        for r in rs:
            ch = ", ".join(f"{k}={v}" for k, v in r["change"].items())
            L.append(f"| {r['try']} | {ch} | {r['val']['iou_martensite']:.4f} | {r['val']['iou_martensite'] - ref:+.4f} | "
                     f"{r['val']['frac_mae_pp']:.2f} | {r['decision']} | {r['llm']['calls']} | ${r['llm']['cost_usd']:.2f} |")
        L.append("")
    L += [*(f"{t}, model per role: " + ", ".join(f"{k} ×{n}" for k, n in tracks[t]["calls_by_role_model"].items()) + "\n"
            for t in tracks if t != "B2"),
          "## 4. How to read this", "",
          f"- B0 seed std on this GPU is {b0['iou_martensite']['std']:.4f}; the harness's noise band for a single run is about 2× that. "
          "All three kept gains are inside it, so they are **not proven**; the agents say so in their final notes.",
          "- Keep rule (`keep_change()` in `src/mh3/config.py`): +0.005 martensite IoU over the B0 mean (first kept) or the best kept try, "
          "fraction MAE at most 0.5 pp worse. B2 try 4 (lr 1e-3 on top of try 3) has the highest IoU observed, 0.8176, "
          "but gained only +0.0019 over kept try 3, so it was reverted as the rule says.",
          "- All three runs, with separate memories, ended with crop 256 in the kept configuration.",
          "- Whether the agents improved the model at all: see \"Did the agents improve the model?\" in [`all_runs.md`](all_runs.md).",
          "- Scores from other GPUs (V100 hub, L4) are not comparable to these; see `docs/submission-data.md`.",
          "- Raw records: `logbook/`, `agent_traces/`, `agent_memory/`, `literature/` and `runs/` in `results/colab_a100/` (B2, B3 run 1) and `results/colab_a100_b3_run2/` (B3 run 2).",
          "- `error_maps/`: error maps of the kept tries of B2 and B3 run 1 for the hardest field (85) and a typical one (101). "
          "All 20 maps per run are in the run folders locally (gitignored).", ""]
    open(os.path.join(a.out, "README.md"), "w", encoding="utf-8").write("\n".join(L))
    all_runs(a.out)
    print("wrote", a.out)


REG = os.path.join(REPO, "harness", "registry", "runs")
A100 = os.path.join(REPO, "results", "colab_a100")
# (run, track, harness version, where it ran, clock of the logbook times, logbook, B0 rows of the same GPU)
ALL_RUNS = [
    ("colab-B2-r1", "B2", "v1.2.0", "Colab L4", "UTC", f"{REG}/colab-B2-r1/logbook.jsonl", f"{REG}/colab-B0/logbook.jsonl"),
    ("colab-B3", "B3", "v1.2.0", "Colab L4", "UTC", f"{REG}/colab-B3/logbook.jsonl", f"{REG}/colab-B0/logbook.jsonl"),
    ("colab-B2-r2", "B2", "v1.2.0", "Colab L4", "UTC", f"{REG}/colab-B2-r2/logbook.jsonl", f"{REG}/colab-B0/logbook.jsonl"),
    ("hub-B2", "B2", "v1.2.1", "TU Wien hub V100", "hub clock", f"{REG}/hub-B2/logbook.jsonl", f"{REG}/hub-B0/logbook.jsonl"),
    ("hub-B3", "B3", "v1.2.1", "TU Wien hub V100", "hub clock", f"{REG}/hub-B3/logbook.jsonl", f"{REG}/hub-B0/logbook.jsonl"),
    ("a100-B2", "B2", "v3.0.0", "Colab A100 (agent on a laptop)", "Vienna", f"{A100}/logbook/B2.jsonl", f"{A100}/b0_rows.jsonl"),
    ("a100-B3-r1", "B3", "v3.0.0", "Colab A100 (agent on a laptop)", "Vienna", f"{A100}/logbook/B3.jsonl", f"{A100}/b0_rows.jsonl"),
    ("a100-B3-r2", "B3", "v3.0.0", "Colab A100 (agent on a laptop)", "Vienna", f"{A100}_b3_run2/logbook/B3.jsonl", f"{A100}/b0_rows.jsonl"),
]


def all_runs(out):
    """Every B2/B3 run we have, each against the B0 of its own GPU."""
    short = {"flips+brightness+scale": "scale aug.", "flips+brightness": "brightness aug.", "unetplusplus": "U-Net++"}
    fmt = lambda ch: " + ".join(f"{short.get(str(v), v)}" if k in ("augment", "arch") else f"{k} {v}" for k, v in ch.items())  # noqa: E731
    L = ["# All agent runs: B2 and B3 across harness versions and GPUs", "",
         "Made by `scripts/final_results.py`. Martensite IoU on the 20 validation images of split_v2, one seed per try, "
         "4 tries of 8 min each per run. Each run is compared only with the B0 (3 seeds) **of the same GPU**: B0 differs by "
         "GPU (V100 0.803, L4 0.800, A100 0.808), so scores across GPUs are not comparable. Validation only; no test scoring.", "",
         "| run | track | harness | where | date, time (clock) | own B0, mean (range of 3 seeds) | last kept IoU | Δ vs B0 mean | Δ vs best B0 seed | highest IoU seen | kept changes | fraction MAE of kept (pp) | LLM calls | LLM cost |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    tries = []
    for run, track, ver, where, clock, log, b0f in ALL_RUNS:
        rows, b0 = read_jsonl(log), [r["val"]["iou_martensite"] for r in read_jsonl(b0f)]
        ref = sum(b0) / len(b0)
        kept = [r for r in rows if r["decision"] == "keep"]
        best = kept[-1]["val"] if kept else None
        t0, t1 = rows[0]["time"], rows[-1]["time"]
        L.append(f"| {run} | {track} | {ver} | {where} | {t0[:10]}, {t0[11:16]}–{t1[11:16]} ({clock}) | {ref:.4f} ({min(b0):.4f}–{max(b0):.4f}) | "
                 + (f"{best['iou_martensite']:.4f} | {best['iou_martensite'] - ref:+.4f} | {best['iou_martensite'] - max(b0):+.4f}" if best else "none kept | – | –")
                 + f" | {max(r['val']['iou_martensite'] for r in rows):.4f} | {' ; '.join(fmt(r['change']) for r in kept) or '–'} | "
                 + (f"{best['frac_mae_pp']:.2f}" if best else "–")
                 + f" | {sum(r['llm']['calls'] for r in rows)} | ${sum(r['llm']['cost_usd'] for r in rows):.2f} |")
        tries.append(f"- **{run}** ({ver}, {where}): " + " · ".join(
            f"{r['try']} {fmt(r['change'])} {r['val']['iou_martensite']:.4f} {'**kept**' if r['decision'] == 'keep' else 'reverted'}" for r in rows))
    L += ["", "## Did the agents improve the model?", "",
          "**Probably, by a small amount, but it is not proven.**", "",
          "For:", "",
          "- 7 of 8 runs kept a change, and each kept score is above the best of the 3 B0 seeds of its GPU.",
          "- On the L4, two runs kept the same setting (scale aug. + lr 0.001) at +0.023 and +0.027. B0 there spans only 0.012.",
          "- On the A100, all three runs ended with crop 256 in the kept configuration.", "",
          "Against:", "",
          "- Every agent try uses seed 0. No kept configuration was trained with other seeds.",
          "- The agent picks from 4 tries on the same 20 validation images it is scored on, so the kept score is biased upwards. "
          "The 7 test images were never scored.",
          "- On the A100 the kept gains (+0.005 to +0.009) are inside the noise band of 0.0087.",
          "- The winning setting changes with the GPU. lr 0.001 helped on the L4 and did not help B0 on the V100 (+0.0021, reverted). "
          "Crop 256 was rejected on the L4. A faster GPU trains more epochs in the 8 minutes, so part of the gain may be a better "
          "fit to the time limit, not a better model.",
          "- There is no random-search control: 4 random menu picks with the same keep rule might do as well.", "",
          "What would settle it: the kept configuration and B0 with the same 3 or more new seeds, then one scoring on the test images.",
          "", "## Every try", "", "Try number, change in that try (on top of what was kept), martensite IoU, decision.", ""] + tries
    L += ["", "## Versions", "",
          "- **v1.2.0** (commit 27d829f): fixed pipeline (`loop.py`), one change per try. Run on Colab L4 on 17 Dec.",
          "- **v1.2.1** (commit 3923a17): v1.2.0 plus two logging fixes. The official hub run, 17 Dec.",
          "- **v3.0.0** (branch feat/t5-t7-harness-v1-3): loop v2 with one main agent session, researcher, analyst and critic as "
          "sub-agents, track memory, a research phase (12 literature calls) and 2–3 cards per try. Run on 18 Dec; the agent ran on "
          "a laptop and trained on a Colab A100, not on the hub V100 as first planned. B3 ran twice that day. See `docs/harness-v3.md`.", "",
          "Sources: `harness/registry/runs/<run>/logbook.jsonl` (v1.2 runs), `results/colab_a100/logbook/` and `results/colab_a100_b3_run2/logbook/` (v3.0.0 runs), "
          "B0 rows from `harness/registry/runs/{hub,colab}-B0/` and `results/colab_a100/b0_rows.jsonl`.", ""]
    open(os.path.join(out, "all_runs.md"), "w", encoding="utf-8").write("\n".join(L))


def b0_default(k):
    return {"arch": "unet", "encoder": "resnet34", "loss": "ce+dice", "martensite_weight": 1,
            "augment": "flips", "crop": 512, "lr": 0.0003, "postprocess": "none"}.get(k)


if __name__ == "__main__":
    main()
