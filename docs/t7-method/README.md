---
ai: claude-code
date: 2026-12-17
status: draft
---

# T7 skill library for the agent loop: pick what you want

Part of #21. Written for loop v2 (`src/mh3/agent/loop_v2.py`, commit 8d31986). All texts are method only: no setting, model, loss or paper is named, so B2 and B3 get the same texts and nothing leaks the answer. Word search for domain words and dashes: 0 hits in all files. Field and tool names checked against `card.py` and `loop_v2.py`. None of it has been run with a model yet.

Every file starts with the same two lines: `# <title>` and `Role: <role>. Use when: <trigger>.` The 5-line header above that is our vault's bookkeeping: cut it when you copy a file into `src/mh3/agent/skills/` (command at the end).

## 1. Default set: use as is

| File | Goes to | Words |
|---|---|---|
| [skills/default/propose.md](skills/default/propose.md) | `skills/propose.md` | 390 |
| [skills/default/research.md](skills/default/research.md) | `skills/research.md` | 250 |
| [skills/default/analyse.md](skills/default/analyse.md) | `skills/analyse.md` | 352 |

Keep your own `critic.md`. These three replace your drafts with no code change: `SKILLS_BY_ROLE["main"]` already loads exactly these names. About 1,000 words per main call.

## 2. On demand: good, but only at their moment

| File | Push when (code fact) |
|---|---|
| [read-error-map.md](skills/on-demand/read-error-map.md) | a run returned `status` ok |
| [failed-run.md](skills/on-demand/failed-run.md) | a run failed |
| [stuck.md](skills/on-demand/stuck.md) | the last two verdicts were refuted or inconclusive, more than one run left |
| [last-try.md](skills/on-demand/last-try.md) | `runs_left == 1` |

Too long to send on all 80 calls for a rare moment. Simplest wiring: append the text to the `run_experiment` result when the fact holds. That is deterministic and the same for B2 and B3. Sketch, and a `read_skill` tool as the other option: [proposals/read-skill-tool.md](proposals/read-skill-tool.md).

## 3. Worth one cheap test (stub runner, no GPU)

- [propose-minimal.md](skills/test/propose-minimal.md) + [research-minimal.md](skills/test/research-minimal.md) against the default set: do 1,000 words beat about 220?
- [critic-reversal.md](skills/test/critic-reversal.md) against your `critic.md`: it keeps your five revise reasons and adds one check (would this evidence look the same if the hypothesis were false?).

Your `bridge_sim.py` lets a Claude Code agent play the model, so the test needs no API money.

## 4. Extra: the reviewer would delete these, look only if you are curious

[skills/extra/](skills/extra/) holds 16 more texts: five other ways to plan (overthink in five passes, strong inference, Bayesian, pre-mortem, council of three), two critic and one research variant, figure reading, B3 model choice as text, a final report, and five built from public skills (error slices, result validation, deepen or pivot, run outcomes, paper claim audit). The reasons for each are in [notes/review.md](notes/review.md). In short: the default set already holds their useful core, and the rest costs words on every call.

## 5. What we found in the loop (facts, your call)

1. `loop_v2.py` L296-298: "call finish when a further run would not teach anything" invites ending with the last run unused. Suggest: "would neither teach anything nor have a fair chance of being kept".
2. The briefing is in every system prompt and says agents run "through their `train` tool". In v2 the tool is `run_experiment`. PR #41 fills the seven ⟦TEAM DECISION⟧ placeholders but still says `train`.
3. `finish(summary)` is kept only in the trace, not in the logbook row or `results/`.
4. `loop_v2.py` L185-186: a configuration whose run failed for an outside reason can never be run again.
5. Dead in v2: `SKILLS_BY_ROLE["researcher"]`, `SUB_CALLS["researcher"]`, the `Analysis` model.

More (prompt caching, two names for the same fraction column, a second paid critic call after a revise): [notes/review.md](notes/review.md), section 4.

## Notes and sources

- [notes/review.md](notes/review.md): the independent review, a verdict per file.
- [notes/on-demand-notes.md](notes/on-demand-notes.md): what each text needs from the loop, with file and line.
- [notes/skill-search.md](notes/skill-search.md): what the public skill registry (skills.sh) has. Nothing loads as is; figure reading would need an image tool, not a text.
- [notes/SOURCES.md](notes/SOURCES.md): licences of the public skills ideas were taken from (all MIT).
- [analysis.md](analysis.md): the first analysis, your 16 sources with verdicts.
- [archive/](archive/): my first card, critic and gates texts, written before `card.py`. Superseded; `gates.md` may still help when checking the logbook.

## Copy without the header

```bash
for f in docs/t7-method/skills/default/*.md; do
  awk 'NR==1 && /^---$/ {h=1; next} h && /^---$/ {h=0; next} !h' "$f" > "src/mh3/agent/skills/$(basename "$f")"
done
```
