# All agent runs: B2 and B3 across harness versions and GPUs

Made by `scripts/final_results.py`. Martensite IoU on the 20 validation images of split_v2, one seed per try, 4 tries of 8 min each per run. Each run is compared only with the B0 (3 seeds) **of the same GPU**: B0 differs by GPU (V100 0.803, L4 0.800, A100 0.808), so scores across GPUs are not comparable. Validation only; no test scoring.

| run | track | harness | where | date, time (clock) | own B0, mean (range of 3 seeds) | last kept IoU | Δ vs B0 mean | Δ vs best B0 seed | highest IoU seen | kept changes | fraction MAE of kept (pp) | LLM calls | LLM cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colab-B2-r1 | B2 | v1.2.0 | Colab L4 | 2026-12-17, 11:55–12:24 (UTC) | 0.8004 (0.7949–0.8067) | 0.8233 | +0.0229 | +0.0166 | 0.8242 | scale aug. ; lr 0.001 | 1.52 | 43 | $1.75 |
| colab-B3 | B3 | v1.2.0 | Colab L4 | 2026-12-17, 12:33–13:04 (UTC) | 0.8004 (0.7949–0.8067) | 0.8148 | +0.0145 | +0.0082 | 0.8192 | U-Net++ | 1.14 | 54 | $1.37 |
| colab-B2-r2 | B2 | v1.2.0 | Colab L4 | 2026-12-17, 13:14–13:45 (UTC) | 0.8004 (0.7949–0.8067) | 0.8275 | +0.0271 | +0.0208 | 0.8275 | scale aug. ; lr 0.001 | 1.29 | 57 | $2.33 |
| hub-B2 | B2 | v1.2.1 | TU Wien hub V100 | 2026-12-17, 15:22–15:51 (hub clock) | 0.8033 (0.8027–0.8044) | 0.8128 | +0.0095 | +0.0084 | 0.8128 | loss focal+dice | 1.50 | 48 | $2.03 |
| hub-B3 | B3 | v1.2.1 | TU Wien hub V100 | 2026-12-17, 16:00–16:28 (hub clock) | 0.8033 (0.8027–0.8044) | none kept | – | – | 0.8055 | – | – | 49 | $1.07 |
| a100-B2 | B2 | v3.0.0 | Colab A100 (agent on a laptop) | 2026-12-18, 06:21–06:52 (Vienna) | 0.8080 (0.8032–0.8116) | 0.8157 | +0.0077 | +0.0041 | 0.8176 | scale aug. + crop 256 | 1.26 | 34 | $2.61 |
| a100-B3-r1 | B3 | v3.0.0 | Colab A100 (agent on a laptop) | 2026-12-18, 07:06–07:37 (Vienna) | 0.8080 (0.8032–0.8116) | 0.8135 | +0.0054 | +0.0019 | 0.8135 | crop 256 | 1.28 | 41 | $2.06 |
| a100-B3-r2 | B3 | v3.0.0 | Colab A100 (agent on a laptop) | 2026-12-18, 22:58–23:29 (Vienna) | 0.8080 (0.8032–0.8116) | 0.8165 | +0.0085 | +0.0049 | 0.8165 | crop 256 + postprocess closing + lr 0.001 | 1.24 | 47 | $2.36 |

LLM calls and cost are the logbook's. Each v3.0.0 run made 2 more calls after its last try ($0.33 to $0.38, see section 2 of [`README.md`](README.md)).

## Did the agents improve the model?

**Probably, by a small amount (+0.007 martensite IoU on the two seeds the agent never saw), but it is not proven.** The number a metallurgist reads, the martensite area fraction, did not get measurably better.

For:

- 7 of 8 runs kept a change, and each kept score is above the best of the 3 B0 seeds of its GPU.
- On the L4, two runs kept the same setting (scale aug. + lr 0.001) at +0.023 and +0.027. B0 there spans only 0.012.
- On the A100, all three runs ended with crop 256 in the kept configuration.
- The kept configuration of a100-B3-r2 also beat B0 on the two seeds the agent never saw: +0.0013 (seed 1) and +0.0134 (seed 2) (see "Seed check" in [`README.md`](README.md)).

Against:

- Every agent try uses seed 0, and only one of the 7 kept configurations was trained on other seeds, with 2 of them.
- The agent picks from 4 tries on the same 20 validation images it is scored on, so the kept score is biased upwards. The 7 test images were never scored.
- On the A100 the kept gains on seed 0 (+0.005 to +0.009) are inside the noise band of 0.0087.
- The winning setting changes with the GPU. lr 0.001 helped on the L4 and did not help B0 on the V100 (+0.0021, reverted). Crop 256 was rejected on the L4. A faster GPU trains more epochs in the 8 minutes, so part of the gain may be a better fit to the time limit, not a better model.
- There is no random-search control: 4 random menu picks with the same keep rule might do as well.

What would settle it: more new seeds for the kept configurations and B0, a random-search control with the same budget, then one scoring on the test images.

## Every try

Try number, change in that try (on top of what was kept), martensite IoU, decision.

- **colab-B2-r1** (v1.2.0, Colab L4): 1 scale aug. 0.8141 **kept** · 2 crop 256 0.8085 reverted · 3 lr 0.001 0.8233 **kept** · 4 loss focal+dice 0.8242 reverted
- **colab-B3** (v1.2.0, Colab L4): 1 brightness aug. 0.8045 reverted · 2 martensite_weight 2 0.8082 reverted · 3 U-Net++ 0.8148 **kept** · 4 lr 0.001 0.8192 reverted
- **colab-B2-r2** (v1.2.0, Colab L4): 1 scale aug. 0.8192 **kept** · 2 U-Net++ 0.8209 reverted · 3 lr 0.001 0.8275 **kept** · 4 loss focal+dice 0.8069 reverted
- **hub-B2** (v1.2.1, TU Wien hub V100): 1 U-Net++ 0.8033 reverted · 2 loss focal+dice 0.8128 **kept** · 3 lr 0.001 0.7907 reverted · 4 scale aug. 0.8114 reverted
- **hub-B3** (v1.2.1, TU Wien hub V100): 1 U-Net++ 0.8050 reverted · 2 lr 0.001 0.8054 reverted · 3 brightness aug. 0.8038 reverted · 4 martensite_weight 2 0.8055 reverted
- **a100-B2** (v3.0.0, Colab A100 (agent on a laptop)): 1 scale aug. 0.8115 reverted · 2 scale aug. + U-Net++ 0.8096 reverted · 3 scale aug. + crop 256 0.8157 **kept** · 4 lr 0.001 0.8176 reverted
- **a100-B3-r1** (v3.0.0, Colab A100 (agent on a laptop)): 1 U-Net++ 0.8002 reverted · 2 brightness aug. 0.8053 reverted · 3 lr 0.001 0.8054 reverted · 4 crop 256 0.8135 **kept**
- **a100-B3-r2** (v3.0.0, Colab A100 (agent on a laptop)): 1 U-Net++ 0.8007 reverted · 2 brightness aug. + lr 0.001 0.8037 reverted · 3 crop 256 + postprocess closing 0.8083 reverted · 4 crop 256 + postprocess closing + lr 0.001 0.8165 **kept**

## Versions

- **v1.2.0** (commit 27d829f): fixed pipeline (`loop.py`), one change per try. Run on Colab L4 on 17 Dec.
- **v1.2.1** (commit 3923a17): v1.2.0 plus two logging fixes. The official hub run, 17 Dec.
- **v3.0.0** (the current code): loop v2 with one main agent session, researcher, analyst and critic as sub-agents, track memory, a research phase (12 literature calls) and 2–3 cards per try. Run on 18 Dec; the agent ran on a laptop and trained on a Colab A100, not on the hub V100 as first planned. B3 ran twice that day. See `docs/agent-loop.md`.

Sources: `harness/registry/runs/<run>/logbook.jsonl` (v1.2 runs), `results/colab_a100/logbook/` and `results/colab_a100_b3_run2/logbook/` (v3.0.0 runs), B0 rows from `harness/registry/runs/{hub,colab}-B0/` and `results/colab_a100/b0_rows.jsonl`.
