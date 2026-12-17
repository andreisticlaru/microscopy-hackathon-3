# T7: the shared briefing (draft)

[`briefing.md`](briefing.md) is **the one page every track starts from**: Daniel for B1, and the agents for B2 and B3. That is R9 ("same B0 information, evaluation rules, compute and literature access"). The agents get the file as it is, so **this README is for the team only**: never put it in an agent's context.

Status: **draft by Daniel**. It needs the team decisions below and Nick's leakage review before any B1 try or agent run uses it.

## What the briefing contains, and where each fact comes from

| Section | Content | Source |
|---|---|---|
| 1 Goal | develop and improve a segmentation model; scores and effort that count | proposal (R4, R11, R12, R14, R15) |
| 2 Material and data | DP800, SEM, labels, split sizes, roles of train/val/test, class balance | proposal + our data (R3, R4); class balance counted on **train only** |
| 3 Scoring | metric definitions, error-map colours | `score_set` and `error_map` (T2 stand-ins) |
| 4 Running a try | command, budget, what may change, literature access | T3 runner, T6 tool, team decisions |
| 5 B0 | config and validation results, seed noise | T4, `results/split_v2/` (R5) |
| 6 Logging | hypothesis, sources, result, decision, effort | R10, R14, R15 |

## Open team decisions (marked ⟦TEAM DECISION⟧ in the briefing)

1. **What may change:** the fixed settings menu (`SEARCH_SPACE` in `src/mh3/config.py`), or free code changes? The proposal says the architecture "is not restricted"; a menu is a stated limitation.
2. **Budget:** tries per track and minutes per try (8 min training is what B0 used).
3. **Keep rule:** a shared rule for "this change is an improvement", or none. Seed noise is ±0.002 martensite IoU, so a rule below that would decide on chance.
4. **Literature for B1:** only the shared tool (Nick's T6, PR #31), or anything? R9 asks for the same literature access.
5. **B1 at all**, and how much (organiser question 3).

## Leakage review checklist (for Nick)

The test from [framing-1.21.md](../framing-1.21.md), Q4: would this page work unchanged for a different segmentation task? Check every line of `briefing.md`:

- [ ] No suggestion of what to try or what works: no architecture, loss, augmentation, resolution or post-processing named as promising, and no "the model struggles with X".
- [ ] B0 is described only by its configuration and scores, without interpretation of its errors.
- [ ] No papers, authors or methods named. The dataset paper (Matdes 2024, nnU-Net) is deliberately **not** cited: it would hand over a known solution and a target score. The Zenodo record is cited for the data only.
- [ ] Nothing about the test fields: their ids, scores or statistics. The class balance is from train only.
- [ ] The proposal's "example observation → design question" table is deliberately **left out**: it names concrete fixes (resolution, multi-scale features, loss and class weighting). Decide whether official challenge text counts as allowed information.
- [ ] The tools say nothing more: check the `--help` of `run_experiment.py` and the literature tool's descriptions. (The `run_experiment.py` help had an example try naming focal+dice and class weights; it was replaced with placeholders in PR #12.)
- [ ] The agent's how-to-work context (David, T7a) adds methods of working only (one change at a time, cite what was read), not domain knowledge.

## What is not in the briefing, on purpose

- Our own results beyond B0: none exist yet, and B1 results must not reach the agents, nor the agents' results reach B1.
- The overlap audit details (which fields overlap): only the rule that overlapping fields share a split.
- Team-internal notes, decisions in progress, this README.
