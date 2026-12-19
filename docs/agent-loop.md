# The agent loop, as the code runs it (harness v3.0.0)

This page describes `src/mh3/agent/loop_v2.py` as it is now, and what the agents really did in our three recorded runs (section 6). Where the two differ, this page says so. How to start a run: [README](../README.md). Flags, output files and how to change the harness: [harness-v3.md](harness-v3.md).

![The agent loop](../figures/agent_loop.png)

## 1. In short

One **main agent** has a single conversation that lasts the whole track. It plans up to 4 training runs. It can call three sub-agents as tools: the **researcher** (reads papers), the **critic** (reviews a proposal before it may train) and the **analyst** (looks at the errors of a finished run). **Code**, not an LLM, checks every proposal, starts the training, scores it and decides whether the change is kept.

The agent changes **settings from a fixed menu** (`SEARCH_SPACE` in `src/mh3/config.py`): architecture, encoder, loss, martensite weight, augmentation, crop, learning rate, post-processing. It writes no code and never sees the 7 test images.

B2 and B3 run the same loop with the same texts. They differ in the model per role, and B3's main agent has one extra tool (`choose_model`) with its skill.

| Role | B2 | B3 at the start | Effort | Session |
|---|---|---|---|---|
| main | Opus 5.5 | Opus 5.5 | medium | one for the whole track, at most 80 model calls |
| researcher | Opus 5.5 | Sonnet 5.5 | low | new each time, at most 10 model calls (16 in the research phase) |
| critic | Opus 5.5 | Sonnet 5.5 | low | new each time, at most 3 model calls |
| analyst | Opus 5.5 | Haiku 5.5 | low | new each time, at most 4 model calls |

## 2. The steps

**Before try 1**

1. `scripts/run_agent.py` checks that the GPU is the one the B0 summary was made on, and that every skill file is listed in the manifest. A mismatch stops the run.
2. **Research phase**, once per track. The researcher gets a fixed question about the problem and the menu, and up to 12 literature calls. Claims whose quotes pass the check go into the track memory as a **brief**.
3. The main agent's session starts.

**Each try.** The main agent chooses the order. Only the steps marked *code* are forced.

1. Optional: `ask_researcher` with one question, about a method or about an error. At most 4 literature calls between two runs.
2. The main agent sends 2 or 3 **hypothesis cards** with `run_experiment`. A card holds the settings to change, the reason, the expected gain in martensite IoU and the evidence.
3. *Code* checks each card: settings in the menu, something changes, not run before, evidence or own reasoning given, every quote found word for word in the passage it cites, every cited passage listed, expected gain at least 0.005, a note on interactions when several settings change. A failing card is dropped. If none is left, the call is rejected and no run is used.
4. *Code* calls the **critic** with the remaining cards. It picks one and says "go" or "revise".
   - The first "revise" of a try sends the cards back to the main agent. No run is used.
   - **After that, the picked card trains, even if the critic says "revise" again.** The critic can delay a run once. It cannot block it.
   - If the critic fails (error or no valid review), nothing is trained and the main agent has to call again.
5. *Code* trains the picked card: 143 images, 8 minutes, seed 0, on the local GPU or on a remote worker.
6. *Code* scores it on the 20 validation images and applies the keep rule: **keep if martensite IoU is at least 0.005 higher and the martensite fraction error at most 0.5 pp worse** than the reference. The reference is the B0 mean, or the last kept run once there is one. A kept change becomes the new starting point.
7. *Code* compares the result with the card's own prediction (confirmed, refuted or inconclusive against the seed noise band), writes the logbook row and adds the decision to memory.
8. Optional: `analyse_run`. The **analyst** looks at the errors and returns observations, possible causes and one open question. The main agent is told to call it after a run. Code doesn't force it.

**End:** after 4 tries, or when the main agent calls `finish`. A crash or a run over 15 minutes counts as a try.

## 3. What each role sees

The system prompt of every role is the same briefing ([briefing.md](briefing/briefing.md): the task, the data, the scores, the menu, B0) plus the role's own skills. Sub-agents start empty each time. They never see the main agent's conversation, only the message below.

| Role | Skills in its system prompt | The message it gets | What it does **not** get | What comes back |
|---|---|---|---|---|
| **main** | `propose`, `research`, `read-figure`; in B3 also `model-choice` | Once, at the start: the **track state** (section 4), the skills that are due, and the instruction to run experiments. After that, only the results of its own tool calls | the papers' text, the error maps, the sub-agents' reasoning | |
| **researcher** | `research`, `read-figure` | the memory notes, one question and its kind, the literature calls left | scores and settings of the runs, except what the notes say | claims with passage id and quote. Code drops every claim whose quote isn't in the passage |
| **critic** | `critic` | the track state, the valid cards as JSON, the expected epochs per card, the main agent's strategy notes | who wrote the cards; which cards code dropped; its own earlier "revise", except through the memory notes | pick, "go" or "revise", issues, reason |
| **analyst** | `analyse`, `read-error-map` | the track state, the numbers of that run, the facts of every validation field, and 6 images: the error maps of the 3 worst fields, for this run and for B0 | the other fields' maps | observations, causes, an open question. It is told to name no setting; code doesn't check that |

In B3 the track state of the main agent also lists how each model did per role. The sub-agents don't see that, so their prompts have the same content in both tracks.

**Skills pushed during the run.** Code adds these texts to the result of a run when they apply: `read-error-map` after a successful run, `failed-run` after a failed one, `stuck` after two runs in a row without a confirmed prediction, `last-try` before the last run.

## 4. The track state and the memory

**Track state** (written by code, `_state()`): tries left, best configuration so far and its scores, the keep rule in numbers, the seed noise band, every run so far (change, hypothesis, scores, decision, epochs, training loss, predicted and actual gain), literature calls left, and the memory notes.

**Memory** (`<results>/agent_memory/<track>.jsonl`): the research brief, searches already sent, papers read, checked quotes, reviews, decisions, analyses and ideas outside the menu. As prompt text it is capped at 6,000 characters. Older notes are shortened first, then left out. The brief and the lists of searches and papers always stay.

**Who gets fresh memory:** each sub-agent, every time it is called. The main agent gets the memory once at the start. Later it knows what its own conversation holds, unless it calls `show_state`.

**Context limit of the main agent.** When its session passes 60,000 tokens, old tool results are cleared, except the last 3 and the results of `run_experiment` and `show_state`.

**After a crash**, the same command continues: finished tries come from the logbook, the notes from the memory file. The old conversation is gone.

## 5. Models in B3

- **By code:** when a role's call fails, its next call uses the next bigger model (Haiku, Sonnet, Opus). A success sets it back.
- **By the main agent:** `choose_model` sets the model of a sub-agent, with a reason that is logged. The main agent keeps its own model.

## 6. What really happened in our three runs

Read from the traces and logbooks in `results/colab_a100/` (B2, B3 run 1) and `results/colab_a100_b3_run2/` (B3 run 2). Four tries each, no failed run, no failed sub-agent. Scores: [results/final](../results/final/README.md).

| | B2 | B3 run 1 | B3 run 2 |
|---|---|---|---|
| `ask_researcher` calls in 4 tries | 1 | 2 | 3 |
| literature calls used in the research phase (of 12) | 8 | 2 | 2 |
| critic reviews, "revise" / all | 2 / 6 | 8 / 8 | 8 / 8 |
| `analyse_run` calls in 4 tries | 1, after try 1 | 1, after try 1 | 1, after try 1 |
| `choose_model` calls | not available | 0 | 0 |
| `show_state` and `inspect_errors` calls | 0 | 0 | 0 |
| largest main agent prompt (tokens) | 38,760 | 43,554 | 44,812 |

What this means:

- **The loop "run, analyse, plan the next run" closed only once per track.** The main agent called the analyst after try 1 and never again. Tries 3 and 4 were planned from scores, not from a new look at the errors.
- **In B3 the critic was no filter.** Sonnet said "revise" in all 16 reviews, so every B3 run trained a card the critic still objected to. It did pick which card ran. In B2, Opus said "go" to every card that ran.
- **B3 is "a model per role, fixed by us".** The main agent never changed a model and no role failed, so neither way of switching models was used.
- **The research phase was mostly unused in B3:** 2 of 12 calls, one search and one paper.
- **The agents did not know how many epochs a setting gets.** We had no speed table for the A100, so every prompt said "expected epochs: not measured on this platform". After a run they saw the real number: about 372 for B0, 226 to 229 for U-Net++ and 610 to 626 for crop 256.
- **The predictions were mostly untestable.** 11 of 12 verdicts were "inconclusive" because the change was smaller than the seed noise. One was "confirmed" (B3 run 2, try 4).
- **The context limit was never reached**, so clearing old results has never been tested in a real run.

## 7. Known weak points

- The logbook misses the main agent's last 2 calls of each run, because they come after the last row. The cost table in [results/final](../results/final/README.md) adds them from the traces.
- One seed per try. The keep threshold (0.005) is close to the seed spread on the A100 (std 0.0043), so a kept change can be luck. One kept configuration was checked on other seeds: [seed check](../results/final/README.md).
- The agent picks on the same 20 images it is scored on.
- Quotes are checked for exact wording, not for whether they support the claim.
- There is no random-search control, so we can't say how much of the gain comes from the agent's reasoning.

**What we would change first:** let code call the analyst after every run, let a second "revise" block the card, measure the speed table before the run, and repeat a kept change on a second seed before it becomes the reference.

## 8. Where it is in the code

| What | File |
|---|---|
| The loop, the tools, the prompts sent to each role | `src/mh3/agent/loop_v2.py` |
| Card format, card checks, prediction verdict | `src/mh3/agent/card.py` |
| Memory | `src/mh3/agent/memory.py` |
| Models, B3 switching, cost | `src/mh3/agent/models.py` |
| Skills and when they apply | `src/mh3/agent/skills/`, `skills_wiring.py` |
| Field facts and error maps for the analyst | `src/mh3/agent/field_facts.py` |
| Literature tool and quote check | `src/mh3/literature/` |
| Keep rule and menu | `src/mh3/config.py` |
| Training and scoring, local or remote | `src/mh3/runner.py`, `src/mh3/remote.py` |

`src/mh3/agent/loop.py` is the older fixed pipeline (v1), used for the 17 Dec runs. This page doesn't describe it.
