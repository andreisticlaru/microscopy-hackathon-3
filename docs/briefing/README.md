# T7: the shared briefing (draft)

[`briefing.md`](briefing.md) is **the one page every agent track starts from**: B2 and B3. That is R9 ("same B0 information, evaluation rules, compute and literature access"). The agents get the file as it is, so **this README is for the team only**: never put it in an agent's context.

Status: **final**, with the team decisions of 17 Dec (CLAUDE.md, "Team decisions"). Leakage-reviewed by Nick (checks 1–6 pass; one leak through the literature tool fixed in #35). Check 7 waits for David's how-to-work notes. One point is still open, marked ⟦STILL OPEN⟧: extra seeds for the best configuration.

## What the briefing contains, and where each fact comes from

| Section | Content | Source |
|---|---|---|
| 1 Goal | develop and improve a segmentation model; scores and effort that count | proposal (R4, R11, R12, R14, R15) |
| 2 Material and data | DP800, SEM, labels, split sizes, roles of train/val/test, class balance | proposal + our data (R3, R4); class balance counted on **train only** |
| 3 Scoring | metric definitions, error-map colours | `src/mh3/metrics.py` (T2). The boundary and region scores are the analyses R11 asks for |
| 4 Running a try | command, budget, what may change, literature access | T3 runner, T6 tool, team decisions |
| 5 B0 | config and validation results, seed noise | T4, `results/split_v2/` (R5) |
| 6 Logging | hypothesis, sources, result, decision, effort | R10, R14, R15 |

## Team decisions in the briefing (17 Dec)

| # | Decision | Decided |
|---|---|---|
| 1 | What may change | only the settings menu; no code changes (limitation: the proposal says the architecture "is not restricted") |
| 2 | Budget | 4 tries per track, 8 min of training each |
| 3 | Failed runs | a crash or a run over 15 min counts as a try |
| 4 | Keep rule | `keep_change()` in `config.py`: +0.005 martensite IoU, fraction error at most 0.5 pp worse |
| 5 | Literature | only Nick's tool, at most 4 calls per try, same for every track |
| 6 | B1 | **not done** (no time); a limitation in the summary, since R6 asks for it |
| 7 | After the last try | one test scoring by the team. **Still open:** 2 extra seeds first? |
| 8 | Which LLMs for B2 / B3 | **still open** (not in the briefing: the agent doesn't need to know) |

## Leakage review checklist (Nick, 17 Dec: checks 1–6 pass; 7 waits for David)

The test from [framing-1.21.md](../framing-1.21.md), Q4: would this page work unchanged for a different segmentation task? Check every line of `briefing.md`:

- [x] No suggestion of what to try or what works: no architecture, loss, augmentation, resolution or post-processing named as promising, and no "the model struggles with X".
- [x] B0 is described only by its configuration and scores, without interpretation of its errors.
- [x] No papers, authors or methods named. The dataset paper (Matdes 2024, nnU-Net) is deliberately **not** cited: it would hand over a known solution and a target score. The Zenodo record is cited for the data only.
- [x] Nothing about the test fields: their ids, scores or statistics. The class balance is from train only.
- [x] The proposal's "example observation → design question" table is deliberately **left out**: it names concrete fixes (resolution, multi-scale features, loss and class weighting). Decide whether official challenge text counts as allowed information.
- [x] The tools say nothing more: check the `--help` of `run_experiment.py` and the literature tool's descriptions. (The `run_experiment.py` help had an example try naming focal+dice and class weights; replaced with placeholders in #12. The literature tool returned the dataset paper for plain searches; it is now hidden from every track, #35.)
- [ ] The agent's how-to-work context (David, T7a) adds methods of working only (one change at a time, cite what was read), not domain knowledge.

## What is not in the briefing, on purpose

- Our own results beyond B0, and one agent track's results: B2's history must not reach B3, nor B3's reach B2.
- The overlap audit details (which fields overlap): only the rule that overlapping fields share a split.
- Team-internal notes, decisions in progress, this README.
