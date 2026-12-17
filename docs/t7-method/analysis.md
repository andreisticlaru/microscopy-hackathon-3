---
ai: claude-code
date: 2026-12-17
status: draft
---

# T7: method-only agent texts from skills (analysis)

For the team only, never in an agent's context. Part of #21.

**Goal.** Give the B2 and B3 agents a way of working, taken from existing skills, with no domain hints. **Leakage test** (from [framing-1.21.md](../framing-1.21.md), Q4): every agent-facing text must work unchanged for another segmentation task.

## What goes where

| File | Who reads it | Content |
|---|---|---|
| [card.md](card.md) | proposer LLM (B2, B3), with the briefing and the track's logbook | the try card: plan and test of one try |
| [critic.md](critic.md) | critic LLM (B2, B3), with one card, the logbook and the tries left | method questions on the card |
| [gates.md](gates.md) | team and a checker script | what the logbook must show before a track's numbers are reported |
| this file | team | sources, changes, leakage and fairness |

Strip the front matter (the first `---` block) of card.md and critic.md when loading them into a prompt. It is there for the vault guard, not for the agent.

## Per skill

### overthink (Nick, `Vaults/.claude/skills/overthink`)
- **What it is.** One idea through five adversarial passes (build, break, verify, cut, reader), with an intrusive-thought question per pass, then a hardened version with surviving risks.
- **What it becomes.** The card's fields. Build → `observation` and `mechanism` (state the claim, define it). Break → `rival` and `refuted_if` (pre-mortem: what result shows it failed). Verify → `evidence` ("Says who?", never cite from memory; `[INFERENCE]` becomes `"own reasoning"`). Cut → one setting per try. Reader → the critic. Its severity scale (blocker, weak) is the critic's.
- **Dropped.** The 3-cycle loop (LLM cost, R14), `brain/state.md` and the style guide (Nick's vault, not the task), the parking lot, the long output format.
- **Leakage.** None: the passes are generic. The intrusive-thought library has a research add-on; only its "quote on the page, word for word" check is used, and the literature tool enforces it in code.

### unlazy (Leonxlnx, MIT, `~/.claude/plugins/synced/.../unlazy`)
- **What it is.** Completion discipline: acceptance gates written to a file before work, runnable checks, done only with evidence, `ABANDON` as an honest exit, and a report audit that re-measures every number.
- **What it becomes.** Gates before work → the card is logged before the run, with its prediction and `refuted_if` (the try's own acceptance test). Runnable checks → [gates.md](gates.md), checked by a script on the logbook. `ABANDON` → a failed try stays in the logbook with a verdict and a lesson. Report audit → the reporting rule: numbers only from the logbook.
- **Dropped.** The Depth Tree, subagents per leaf, the Stop hook, "full effort per leaf" (the budget is fixed: 4 tries, 8 minutes).
- **Leakage.** None. **Fairness.** The gates check the team decisions themselves (4 tries, menu only, keep rule, 4 literature calls), so a track that breaks one is caught.

### llm-council (Karpathy's method, `~/.claude/plugins/synced/.../llm-council`)
- **What it is.** Five advisors with different lenses answer independently, review each other anonymously (strongest, biggest blind spot, what all missed), and a chairman decides.
- **What it becomes.** One anonymous critic per try, before the run. The lenses become its questions: Contrarian → rival and refutation; First Principles → observation and mechanism; Executor → budget; Outsider → "no knowledge of the material". The proposer and the critic do not know who the other is (the council's anonymity, against deference to a model name).
- **Dropped.** Five advisors plus five reviewers plus a chairman: 11 calls per try. Too costly for R14 and it would dominate B3's model choice. The **workspace scan** is dropped on purpose: it reads `CLAUDE.md` and memory files, which name the dataset paper and our results. That would be a direct leak.
- **Leakage.** The critic may not propose settings, so it cannot add domain knowledge to the card. It is told not to use knowledge about the material; that cannot be enforced, but it is the same for both tracks.

### Andrei's skills
Pending: Nick pastes them, then each gets the same four lines (what it is, what it becomes, dropped, leakage and fairness). Read in full, nothing installed.

## Fairness (R9, R14)

- B2 and B3 get the same card.md and critic.md, word for word.
- **B2:** the critic is the same single LLM as the proposer (B2 uses one LLM). **B3:** the selector picks the critic's model like any other task, and logs model and rationale.
- One critic call per try and at most one card revision, in both tracks. Critic and lesson calls count in each track's LLM use.
- The critic has no tools, so the literature budget stays 4 calls per try for the proposer only.

## Leakage check of the agent-facing texts

| Check | card.md | critic.md |
|---|---|---|
| Names no setting, option or method as promising | pass | pass |
| Names no paper or author | pass | pass |
| No result beyond B0's noise bands (already in the briefing) | pass | pass |
| Works for another segmentation task after renaming the 3 metric names | pass | pass |

## Open points

- **Noise bands for the two fraction scores** (±0.40 pp and ±0.18 pp) are a proposal: 2 × the B0 std over 3 seeds (`results/split_v2/b0_summary.json`). Only the IoU band (±0.002) is a team decision.
- **Evidence id.** The card asks for the passage id, not just a paper id: `check_evidence` needs the passage to match the quote, and the passage id names its paper.

## Flag: `scripts/agent_loop.py` (feat/agent-loop) differs from the decisions

| In agent_loop.py | Team decision |
|---|---|
| `KNOBS` has 4 settings: `loss`, `augment`, `postprocess`, `learning_rate` | `SEARCH_SPACE` has 8: also `arch`, `encoder`, `martensite_weight`, `crop` |
| `learning_rate` | the key is `lr` |
| `augment` options `brightness`, `brightness+flips` | not in the menu (`flips+brightness`, `flips+brightness+scale`); `validate_config()` would reject them |
| `loss` options lack `focal+dice` | in the menu |
| keeps a try if `iou_martensite` simply goes up | `keep_change()`: +0.005 IoU and fraction error at most 0.5 pp worse |
| own logbook format (`scores`, no `decision`, no `frac_mae_pp`) | `run_experiment.py` row format, which G7 and the summary script read |
| `SYSTEM` prompt says "why it should help for this steel" | method-only texts (card.md) |
| `PAPER_IDEAS` names the dataset paper (fake proposer only) | the paper is hidden from every track; fine only if this list never reaches a prompt |

Proposal for the owners: build the choices from `SEARCH_SPACE`, train through `run_experiment()`, decide with `keep_change()`, and replace `SYSTEM` with the briefing plus card.md.
