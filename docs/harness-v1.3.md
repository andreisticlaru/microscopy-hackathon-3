# Harness v1.3: what the v1.2 runs showed, and what changed

**Status:** proposal on `feat/t5-t7-harness-v1-3` (T5, T7), 18 Dec. Configuration change only (minor step): skills, the briefing and the state text the roles read. The loop, roles, judge and keep rule are unchanged, and so are the team decisions (menu, 4 tries, 8 min, 4 literature calls).

## What the 27 agent tries of v1.2 show (`harness/registry/runs/`)

| Finding | Evidence |
|---|---|
| Every try changed exactly one setting | 24 of 24 agent tries, 6 tracks |
| All tracks circled the same 5 ideas | U-Net++, focal+dice, lr 0.001, scale augment, martensite weight 2 |
| Single settings rarely clear the keep threshold (+0.005) | hub B3: 4 tries at +0.0017 to +0.0022, all reverted, track ends at B0 |
| Only one hub gain | hub B2 try 2, focal+dice: 0.8128 (+0.0095), kept |
| Parts of the menu never tried | `encoder`, `postprocess`, `lr=0.0001` in no track; `crop` and `fpn` not on the hub |
| The training time limit was never reasoned about | U-Net++ trained 148 epochs vs B0's ~265; no role saw epoch counts |
| The literature budget was not the bottleneck | 1–2 searches per try, never 4 calls |

**Why:** `propose.md` asked for "one setting per try", and `critic.md` treated several changes as an attribution problem. That is good science, but with 4 tries and a keep threshold 2.5× the seed noise it can leave a track with nothing kept. The skills never stated this trade-off.

## Changes in v1.3

| File | Change |
|---|---|
| `skills/propose.md` | Size the change to the budget: one setting *or* several settings that each have a reason; no repeat of a reverted change without a new reason; the training time is fixed, not the epochs; look at the whole menu |
| `skills/critic.md` | Attribution: several changes are fine when each has a reason. Noise check also asks whether the predicted gain can pass the keep threshold |
| `skills/analyse.md` | Compare the epochs with the reference before blaming the setting |
| `loop.py` (state text) | Shows the keep threshold, the settings no try has changed, and the epochs of every try (`epochs` also goes into the logbook row and the analyst's numbers) |
| `briefing.md` | B0 trains 263–266 epochs in the 8 minutes; training stops at the time limit |

**Leakage:** no setting value is recommended anywhere. The texts describe how to reason (budget, threshold, training time, coverage); the numbers shown are the agent's own logbook and B0, which every track already had.

## Not changed, and why

- **Literature calls stay at 4:** no track used all 4.
- **Keep rule and seeds:** team decisions. A proposal outside v1.3: the Colab B0 spread (0.012) shows a single seed can't support a +0.005 decision on noisier platforms.
