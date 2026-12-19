"""Final B0/B2/B3 comparison on the validation set (T12; R11 to R15).

    python scripts/final_results.py                 # reads results/colab_a100, writes results/final/

Reads the B0 summary and the B2/B3 logbooks of one platform folder and writes
results/final/README.md (the tables) and results/final/final_results.json (the same numbers).
Validation scores only: the one test scoring (scripts/final_test.py, make_results.py) was not run.
"""

import argparse
import glob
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


def seed_check(results, kept):
    """B0 and B3 run 2's kept configuration on the same seeds (scripts/seed_check.py). Seed 0 is the agent's own try."""
    b0 = {r["seed"]: r["val"] for r in read_jsonl(os.path.join(results, "b0_rows.jsonl"))}
    new = {r["seed"]: r["val"] for r in read_jsonl(os.path.join(results + "_seed_check", "seed_check.jsonl"))}
    keys = ("iou_martensite", "frac_mae_pp")
    rows = [{"seed": s, "picked_on_this_seed": s == 0, "B0": {k: b0[s][k] for k in keys}, "kept": {k: v[k] for k in keys}}
            for s, v in [(0, kept), *sorted(new.items())]]
    unseen = [r for r in rows if not r["picked_on_this_seed"]]
    mean = lambda who, k: sum(r[who][k] for r in unseen) / len(unseen)  # noqa: E731
    return {"rows": rows, "unseen_seeds_mean": {who: {k: mean(who, k) for k in keys} for who in ("B0", "kept")},
            "better_on": sum(r["kept"]["iou_martensite"] > r["B0"]["iou_martensite"] for r in unseen), "unseen": len(unseen)}


def seed_table(sc):
    line = lambda name, a, b: (f"| {name} | {a['iou_martensite']:.4f} | {b['iou_martensite']:.4f} | "  # noqa: E731
                               f"{b['iou_martensite'] - a['iou_martensite']:+.4f} | {a['frac_mae_pp']:.2f} → {b['frac_mae_pp']:.2f} |")
    m = sc["unseen_seeds_mean"]
    return ["| seed | B0 | kept configuration | Δ IoU martensite | fraction MAE, B0 → kept (pp) |", "|---|---|---|---|---|",
            *(line(f"{r['seed']} (the agent picked on this one, not counted)" if r["picked_on_this_seed"] else r["seed"],
                   r["B0"], r["kept"]) for r in sc["rows"]),
            line(f"**mean of the {sc['unseen']} unseen seeds**", m["B0"], m["kept"])]


def closing_calls(results, track):
    """The main agent's LLM calls after the last try (finish and its last line). The logbook has no row for them."""
    trace, = glob.glob(os.path.join(results, "agent_traces", f"{track}-*.txt"))
    calls = []
    for line in open(trace, encoding="utf-8"):
        kind, _, rest = line[9:].partition(" ")
        if kind == "try_end":
            calls = []
        elif kind == "llm_end":
            calls.append(json.loads(rest))
    tok = {k: sum(c[k] for c in calls) for k in ("tokens_in", "tokens_out")}
    return {"calls": len(calls), **tok, "cost_usd": (tok["tokens_in"] * 4 + tok["tokens_out"] * 20) / 1e6}  # Opus 5.5 prices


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
    tracks = {n: {**track_summary(logs[n]), "literature": literature(d, t), "closing_calls": closing_calls(d, t)} for n, (d, t) in where.items()}
    ref = b0["iou_martensite"]["mean"]
    assert all(v["best_val"] for v in tracks.values()), "a track kept no change"
    sc = seed_check(a.results, tracks["B3 run 2"]["best_val"])

    os.makedirs(a.out, exist_ok=True)
    json.dump({"platform": b0["device"], "B0": b0, **tracks, "seed_check_B3_run_2": sc}, open(os.path.join(a.out, "final_results.json"), "w"), indent=2)

    L = [f"# Final results: B0, B2, B3 (harness v3.0.0, {b0['device']})", "",
         "Made by `scripts/final_results.py` from `results/colab_a100/` (B0 summary, B2/B3 logbooks). "
         "All scores are on the **20 validation images** of `data/splits/split_v2.json`; the one test scoring was not run. "
         "Same GPU for all three tracks, 8 minutes of training per run. The agent runs and the seed check were made on 18 and 19 Dec, after the hand-in deadline. No B1 (no time). Numbers in `final_results.json`. "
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
            ("LLM calls in the logbook (errors)", lambda v: f"{v['llm_calls']} ({v['llm_errors']})"),
            ("tokens in / out", lambda v: f"{v['tokens_in']:,} / {v['tokens_out']:,}"),
            ("LLM time (s)", lambda v: f"{v['llm_seconds']:.0f}"),
            ("LLM cost in the logbook (USD)", lambda v: f"${v['cost_usd']:.2f}"),
            ("closing calls after try 4, in no logbook row", lambda v: "{calls}, ${cost_usd:.2f}".format(**v["closing_calls"])),
            ("**LLM cost of the whole run (USD)**", lambda v: f"**${v['cost_usd'] + v['closing_calls']['cost_usd']:.2f}**"),
            ("calls per model", lambda v: ", ".join(f"{m.replace('claude-', '')} {n}" for m, n in v["calls_by_model"].items())),
            ("literature, research phase: searches / reads", lambda v: "{searches} / {reads}".format(**v["literature"]["research_phase"])),
            ("literature, during tries: searches / reads", lambda v: "{searches} / {reads}".format(**v["literature"]["tries"])),
            ("evidence records (quotes checked against the paper)", lambda v: str(v["literature"]["evidence_records"]))]
    L += [f"| {lab} | " + " | ".join(f(tracks[t]) for t in tracks) + " |" for lab, f in rows]
    L += ["", f"B0: 3 runs × 8 min on the same GPU, no LLM. Setup effort (building the harness and tools) was not timed.", ""]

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
          "## 4. Seed check: is the gain still there on other seeds?", "",
          "Every agent try uses seed 0, so an agent could keep a change that is only lucky on that seed. "
          "After the runs we trained the kept configuration of **B3 run 2** again on seeds 1 and 2, same A100 type, same 8 minutes, "
          "and compared it with the B0 runs of the same seeds (`scripts/seed_check.py`, records in `results/colab_a100_seed_check/`).", "",
          *seed_table(sc), "",
          f"- Better than B0 on {sc['better_on']} of {sc['unseen']} unseen seeds, so the gain is **probably real, but small and not proven**. "
          "Two seeds are too few, and most of the mean comes from seed 2, where B0 was weak.",
          "- The martensite fraction error did **not** improve: it is the same within the spread.",
          "- The 20 images are the ones the agent selected on, so the numbers still lean in its favour.",
          "- Only this one configuration was checked. The kept configurations of B2 and B3 run 1 have one seed each.", "",
          "## 5. How to read this", "",
          f"- B0 seed std on this GPU is {b0['iou_martensite']['std']:.4f}; the harness's noise band for a single run is about 2× that. "
          "All three kept gains on seed 0 are inside it, so a single run proves nothing; the agents say so in their final notes.",
          "- Keep rule (`keep_change()` in `src/mh3/config.py`): +0.005 martensite IoU over the B0 mean (first kept) or the best kept try, "
          "fraction MAE at most 0.5 pp worse. B2 try 4 (lr 1e-3 on top of try 3) has the highest IoU observed, 0.8176, "
          "but gained only +0.0019 over kept try 3, so it was reverted as the rule says.",
          "- All three runs, with separate memories, ended with crop 256 in the kept configuration.",
          "- Whether the agents improved the model at all: see \"Did the agents improve the model?\" in [`all_runs.md`](all_runs.md).",
          "- Scores from other GPUs (V100 hub, L4) are not comparable to these; each is shown against its own B0 in [`all_runs.md`](all_runs.md).",
          "- Raw records: `logbook/`, `agent_traces/`, `agent_memory/`, `literature/` and `runs/` in `results/colab_a100/` (B2, B3 run 1) and `results/colab_a100_b3_run2/` (B3 run 2).",
          "- `error_maps/`: error maps of the kept tries of B2 and B3 run 1 for the hardest field (85) and a typical one (101). "
          "All 20 maps per run are in the run folders locally (gitignored).", ""]
    open(os.path.join(a.out, "README.md"), "w", encoding="utf-8").write("\n".join(L))
    all_runs(a.out, sc)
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


def all_runs(out, sc):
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
    deltas = [f"{r['kept']['iou_martensite'] - r['B0']['iou_martensite']:+.4f} (seed {r['seed']})"
              for r in sc["rows"] if not r["picked_on_this_seed"]]
    L += ["", "LLM calls and cost are the logbook's. Each v3.0.0 run made 2 more calls after its last try ($0.33 to $0.38, see section 2 of "
          "[`README.md`](README.md))."]
    L += ["", "## Did the agents improve the model?", "",
          "**Probably, by a small amount (+0.007 martensite IoU on the two seeds the agent never saw), but it is not proven.** The number a metallurgist reads, "
          "the martensite area fraction, did not get measurably better.", "",
          "For:", "",
          "- 7 of 8 runs kept a change, and each kept score is above the best of the 3 B0 seeds of its GPU.",
          "- On the L4, two runs kept the same setting (scale aug. + lr 0.001) at +0.023 and +0.027. B0 there spans only 0.012.",
          "- On the A100, all three runs ended with crop 256 in the kept configuration.",
          "- The kept configuration of a100-B3-r2 also beat B0 on the two seeds the agent never saw: "
          f"{' and '.join(deltas)} (see \"Seed check\" in [`README.md`](README.md)).", "",
          "Against:", "",
          "- Every agent try uses seed 0, and only one of the 7 kept configurations was trained on other seeds, with 2 of them.",
          "- The agent picks from 4 tries on the same 20 validation images it is scored on, so the kept score is biased upwards. "
          "The 7 test images were never scored.",
          "- On the A100 the kept gains on seed 0 (+0.005 to +0.009) are inside the noise band of 0.0087.",
          "- The winning setting changes with the GPU. lr 0.001 helped on the L4 and did not help B0 on the V100 (+0.0021, reverted). "
          "Crop 256 was rejected on the L4. A faster GPU trains more epochs in the 8 minutes, so part of the gain may be a better "
          "fit to the time limit, not a better model.",
          "- There is no random-search control: 4 random menu picks with the same keep rule might do as well.", "",
          "What would settle it: more new seeds for the kept configurations and B0, a random-search control with the same budget, "
          "then one scoring on the test images.",
          "", "## Every try", "", "Try number, change in that try (on top of what was kept), martensite IoU, decision.", ""] + tries
    L += ["", "## Versions", "",
          "- **v1.2.0** (commit 27d829f): fixed pipeline (`loop.py`), one change per try. Run on Colab L4 on 17 Dec.",
          "- **v1.2.1** (commit 3923a17): v1.2.0 plus two logging fixes. The official hub run, 17 Dec.",
          "- **v3.0.0** (the current code): loop v2 with one main agent session, researcher, analyst and critic as "
          "sub-agents, track memory, a research phase (12 literature calls) and 2–3 cards per try. Run on 18 Dec; the agent ran on "
          "a laptop and trained on a Colab A100, not on the hub V100 as first planned. B3 ran twice that day. See `docs/agent-loop.md`.", "",
          "Sources: `harness/registry/runs/<run>/logbook.jsonl` (v1.2 runs), `results/colab_a100/logbook/` and `results/colab_a100_b3_run2/logbook/` (v3.0.0 runs), "
          "B0 rows from `harness/registry/runs/{hub,colab}-B0/` and `results/colab_a100/b0_rows.jsonl`.", ""]
    open(os.path.join(out, "all_runs.md"), "w", encoding="utf-8").write("\n".join(L))


def b0_default(k):
    return {"arch": "unet", "encoder": "resnet34", "loss": "ce+dice", "martensite_weight": 1,
            "augment": "flips", "crop": 512, "lr": 0.0003, "postprocess": "none"}.get(k)


if __name__ == "__main__":
    main()
