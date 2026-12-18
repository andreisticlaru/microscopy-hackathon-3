# All agent runs: B2 and B3 across harness versions and GPUs

Made by `scripts/final_results.py`. Martensite IoU on the 20 validation images of split_v2, one seed per try, 4 tries of 8 min each per run. Each run is compared only with the B0 (3 seeds) **of the same GPU**: B0 differs by GPU (V100 0.803, L4 0.800, A100 0.808), so scores across GPUs are not comparable. Validation only; no test scoring.

| run | track | harness | where | date, time (clock) | own B0 | best kept IoU | Δ vs own B0 | highest IoU seen | kept changes | fraction MAE of kept (pp) | LLM calls | LLM cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| colab-B2-r1 | B2 | v1.2.0 | Colab L4 | 2026-12-17, 11:55–12:24 (UTC) | 0.8004 | 0.8233 | +0.0229 | 0.8242 | scale aug. ; lr 0.001 | 1.52 | 43 | $1.75 |
| colab-B3 | B3 | v1.2.0 | Colab L4 | 2026-12-17, 12:33–13:04 (UTC) | 0.8004 | 0.8148 | +0.0145 | 0.8192 | U-Net++ | 1.14 | 54 | $1.37 |
| colab-B2-r2 | B2 | v1.2.0 | Colab L4 | 2026-12-17, 13:14–13:45 (UTC) | 0.8004 | 0.8275 | +0.0271 | 0.8275 | scale aug. ; lr 0.001 | 1.29 | 57 | $2.33 |
| hub-B2 | B2 | v1.2.1 | TU Wien hub V100 | 2026-12-17, 15:22–15:51 (hub clock) | 0.8033 | 0.8128 | +0.0095 | 0.8128 | loss focal+dice | 1.50 | 48 | $2.03 |
| hub-B3 | B3 | v1.2.1 | TU Wien hub V100 | 2026-12-17, 16:00–16:28 (hub clock) | 0.8033 | none kept | – | 0.8055 | – | – | 49 | $1.07 |
| a100-B2 | B2 | v3.0.0 | Colab A100 (agent on a laptop) | 2026-12-18, 06:21–06:52 (Vienna) | 0.8080 | 0.8157 | +0.0077 | 0.8176 | scale aug. + crop 256 | 1.26 | 34 | $2.61 |
| a100-B3 | B3 | v3.0.0 | Colab A100 (agent on a laptop) | 2026-12-18, 07:06–07:37 (Vienna) | 0.8080 | 0.8135 | +0.0054 | 0.8135 | crop 256 | 1.28 | 41 | $2.06 |

## Reading

- The two L4 B2 runs used the same code and kept the same two changes (scale aug., lr 0.001), ending 0.0042 apart: that is the run-to-run spread of one agent.
- Every B2 run kept something. B3 kept nothing on the hub (v1.2.1) and kept one change in the other two runs.
- v3.0.0 is the only version that combined changes in one try (B2 tries 2 and 3) and the only one that kept crop 256; B2 and B3 both kept it.
- Gains are one seed per try against a 3-seed B0 (L4 seed range 0.012, A100 std 0.0043), so none is proven without more seeds.

## Every try

Try number, change in that try (on top of what was kept), martensite IoU, decision.

- **colab-B2-r1** (v1.2.0, Colab L4): 1 scale aug. 0.8141 **kept** · 2 crop 256 0.8085 reverted · 3 lr 0.001 0.8233 **kept** · 4 loss focal+dice 0.8242 reverted
- **colab-B3** (v1.2.0, Colab L4): 1 brightness aug. 0.8045 reverted · 2 martensite_weight 2 0.8082 reverted · 3 U-Net++ 0.8148 **kept** · 4 lr 0.001 0.8192 reverted
- **colab-B2-r2** (v1.2.0, Colab L4): 1 scale aug. 0.8192 **kept** · 2 U-Net++ 0.8209 reverted · 3 lr 0.001 0.8275 **kept** · 4 loss focal+dice 0.8069 reverted
- **hub-B2** (v1.2.1, TU Wien hub V100): 1 U-Net++ 0.8033 reverted · 2 loss focal+dice 0.8128 **kept** · 3 lr 0.001 0.7907 reverted · 4 scale aug. 0.8114 reverted
- **hub-B3** (v1.2.1, TU Wien hub V100): 1 U-Net++ 0.8050 reverted · 2 lr 0.001 0.8054 reverted · 3 brightness aug. 0.8038 reverted · 4 martensite_weight 2 0.8055 reverted
- **a100-B2** (v3.0.0, Colab A100 (agent on a laptop)): 1 scale aug. 0.8115 reverted · 2 scale aug. + U-Net++ 0.8096 reverted · 3 scale aug. + crop 256 0.8157 **kept** · 4 lr 0.001 0.8176 reverted
- **a100-B3** (v3.0.0, Colab A100 (agent on a laptop)): 1 U-Net++ 0.8002 reverted · 2 brightness aug. 0.8053 reverted · 3 lr 0.001 0.8054 reverted · 4 crop 256 0.8135 **kept**

## Versions

- **v1.2.0** (commit 27d829f): fixed pipeline (`loop.py`), one change per try. Run on Colab L4 on 17 Dec.
- **v1.2.1** (commit 3923a17): v1.2.0 plus two logging fixes. The official hub run, 17 Dec.
- **v3.0.0** (branch feat/t5-t7-harness-v1-3): loop v2 with one main agent session, researcher, analyst and critic as sub-agents, track memory, a research phase (12 literature calls) and 2–3 cards per try. Run on 18 Dec; the agent ran on a laptop and trained on a Colab A100, not on the hub V100 as first planned. See `docs/harness-v3.md`.

Sources: `harness/registry/runs/<run>/logbook.jsonl` (v1.2 runs), `results/colab_a100/logbook/` (v3.0.0 runs), B0 rows from `harness/registry/runs/{hub,colab}-B0/` and `results/colab_a100/b0_rows.jsonl`.
