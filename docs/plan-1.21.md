# Challenge 1.21: team plan

What we must deliver, the tasks that get us there, and who owns each. **Live status is on GitHub:** [board](https://github.com/users/andreisticlaru/projects/1) and [tracker issue #29](https://github.com/andreisticlaru/microscopy-hackathon-3/issues/29). How that works: [tracking.md](tracking.md).

- **Why:** [framing-1.21.md](framing-1.21.md) (read first) and the official [proposal](../topic/github/proposal.md).
- **Detailed reference:** [super plan](superpowers/plans/2026-12-16-challenge-1.21-super-plan.md), which holds the code-level contracts (file names, signatures, config menu). Use it if useful. This page is the plan we follow.
- **How to pick up a task:** read its section here, write your own sub-plan if you want one, build on a branch off `dev`, open a PR into `dev` (see CLAUDE.md).

**Status as of Wed 16 Dec, ~21:45 Vienna.** The only hard deadline is the submission, **Fri 18 Dec 05:59 Vienna**. Local presentation Thu 15:00 (we show what we have). There is no official code freeze.

## 1. The challenge in one paragraph

We don't just build the best steel segmentation model. We build an **agent that does an ML researcher's job**: read the data, search the literature, design, train, analyse errors, improve. Then we **measure it against a human** on the DP800 ferrite–martensite SEM benchmark. The result is a comparison table: B0 baseline, B1 human, B2 agent with one LLM, B3 agent that picks the LLM per task. It covers accuracy, phase-fraction error, human time, GPU time and LLM cost. The trap is **leakage**: if we feed the agent our own answers (chosen architecture, curated papers, tuned settings), we measure ourselves, not the agent.

## 2. Requirements

From the proposal (R1–R16) and the hackathon rules (R17–R20).

| ID            | Requirement                                                                                                                                                                                                                                           |
| ------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **R1**  | **Agentic system:** a main agent coordinates priorities and LLM selection. A replaceable segmentation research module designs, runs and evaluates experiments.                                                                                  |
| **R2**  | **Tools:** literature search with full-text access, image/mask inspection, training and inference, numerical evaluation, visualisation.                                                                                                         |
| **R3**  | **Data:** 170 DP800 image–mask pairs, labels 0 ferrite, 1 martensite, 255 ignore. 255 is left out of loss and metrics. Split 143/20/7. Audit leakage (same field, derived crops). Keep the source attribution (Zenodo 11224127, CC BY 4.0).    |
| **R4**  | **Test-set rule:** train fits weights, validation selects, test scores the selected config **once**. No tuning on test. Record any test exposure.                                                                                         |
| **R5**  | **B0:** one common baseline (model, config, result) shared by all conditions.                                                                                                                                                                   |
| **R6**  | **B1, researcher-led:** a human reviews literature, chooses architecture and settings, runs code, interprets results and picks the next experiment, **without** an agent.                                                                 |
| **R7**  | **B2, single-LLM agent:** the agent does literature-guided design, execution, validation and improvement with one LLM.                                                                                                                          |
| **R8**  | **B3, task-dependent LLMs:** same workflow and tools as B2, but the main agent selects or changes LLMs per task based on task needs, response quality, failure history, latency and cost. It logs the model, rationale, calls, tokens and time. |
| **R9**  | **Comparable conditions:** same split, B0 information, evaluation rules, compute and literature access for every condition. Each keeps its own experiment history. Compare at similar resource use.                                             |
| **R10** | **Literature-linked decisions:** record what was actually read. Link each decision to its references, applicability and expected effect. Search again when a new error appears.                                                                 |
| **R11** | **Segmentation metrics:** IoU per phase, mean IoU, precision, recall; ferrite and martensite reported separately.                                                                                                                               |
| **R12** | **Phase-fraction metrics:** signed error and mean absolute error of image-level martensite area fraction, in percentage points.                                                                                                                 |
| **R13** | **Visual error analysis:** the same field shown as SEM input, ground truth, B0 prediction, improved prediction and error map. Relate score changes to real microstructure (small islands, boundaries).                                          |
| **R14** | **Efficiency:** human time and interventions, training and total runtime, LLM calls, tokens, latency, retries, cost. **Setup effort recorded separately** from recurring work.                                                            |
| **R15** | **Experiment log:** references, hypotheses, validation results and decisions. Failed experiments are kept. Report the best observed config, no "global optimum" claim. Accuracy and efficiency reported as separate outcomes.                   |
| **R16** | **Reproducibility:** selected architecture, settings, code and trained weights; split identities, seeds and software versions recorded.                                                                                                         |
| **R17** | **Video:** about 2 minutes, link works without login.                                                                                                                                                                                           |
| **R18** | **Summary:** 1–2 pages, Google Doc shared with "anyone with the link".                                                                                                                                                                         |
| **R19** | **Public GitHub repo:** README on how to run, license, open data/code/results, demo runs on free compute (Colab).                                                                                                                               |
| **R20** | **Local presentation:** 2–3 min at TU Wien, Thu 15:00–18:00.                                                                                                                                                                                  |

## 3. Team decisions that shape the work

Change these only as a team.

| Decision                                                                                                                                                       | Why                                                                                                |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| **Same information for every track.** B1, B2 and B3 start from the same task card, B0 config and scores, and the same toolset.                           | No leakage (R9). Otherwise we measure our preparation, not the agent.                              |
| **Same toolset for human and agent.** Both run experiments through the same training/scoring tool.                                                       | The only difference between tracks is who decides (R9).                                            |
| **Same budget per track:** a fixed number of ~10-minute GPU runs (planned 6, minimum 2).                                                                 | Comparable resources (R9).                                                                         |
| **The agent picks settings from a fixed menu.** It doesn't write training code.                                                                          | Cheap, reproducible, fair to B1. Narrower than the proposal; reported as a limitation.             |
| **One keep-or-revert rule for every track:** keep a change only if martensite IoU rises clearly (above seed noise) and fraction error doesn't get worse. | Fair comparison; fraction error is the physical number.                                            |
| **B1 uses no LLM for design decisions** (autocomplete is fine).                                                                                          | Otherwise B1 is no longer "without an agent" (R6).                                                 |
| **LangChain for every LLM call.**                                                                                                                        | Works with any LLM provider, so B3 can mix models (R8).                                            |
| **The agent runs on the hub, next to the V100.** One GPU job at a time.                                                                                  | No remote plumbing; clean GPU-time numbers. The hub reaches the Anthropic API and arXiv (checked). |
| **Everyone logs setup hours.**                                                                                                                           | Setup vs recurring cost (R14, framing Q5).                                                         |

## 4. What already exists (and with what data)

- **Data (T1, partly):** the organisers' prepared 143/20/7 subset is **not public yet**. Daniel built our own version on the hub (`~/mh3data`) from the original Zenodo archive:
  - RGB masks converted to 0 ferrite / 1 martensite / 255 ignore (the paper's damage class and a 1-px black border both go to 255).
  - 684 `*_cropped_*` files excluded, since crops would leak across splits.
  - Test = the paper's 7 test images (ids 164–170), then 20 val and 143 train.
  - **None of the download, conversion or split code is in the repo yet.** It exists only on the hub.
- **Scoring (T2, partly):** stand-ins for scores and error maps in `src/mh3/_stubs.py` (PR #12). They look right but have no tests.
- **Training toolset (T3, done):** config menu, trainer, experiment runner, logbook stand-in. PR #12, open.
- **B0 (T4, done):** 3 seeds on the V100, 8 GPU-min each. PR #13, open. Martensite IoU **0.800 ± 0.003**, ferrite IoU 0.922, mIoU 0.861, martensite fraction MAE **1.29 ± 0.10 pp** (signed +0.49 pp, so B0 slightly over-reports martensite). The seed noise (2 × std = 0.006) is just above our keep threshold (0.005); see section 9.
- **Agent loop (T5):** only David's starting point (PR #5): a loop with a fake proposer, Anthropic SDK, not LangChain.
- **Video material (T14, starting point):** David's PR #4 (`david/explainers-1.21`) has a draft submission video, narration, explainer pictures and a tool survey. It also sets the minimum scope: B0 × 3 seeds plus 2 logged tries per track.
- **Everything else:** not started. All remote branches were checked on Wed 21:45. Nothing else is pushed beyond the PRs above (no branches yet for T5 on LangChain, T6, T7, T8).

## 5. Progress overview

Snapshot of Wed 16 Dec 21:45. **The live status is on the [board](https://github.com/users/andreisticlaru/projects/1);** each task's issue is linked below.

| Task                              | Owner                               | Status                          | Issue |
| --------------------------------- | ----------------------------------- | ------------------------------- | ----- |
| T1 Data + split                   | Andrei & Daniel                     | 🟡 stand-in on hub, not in repo | #15 |
| T2 Scoring + error maps           | Andrei                              | 🟡 stand-in, no tests           | #16 |
| T3 Training toolset               | Daniel                              | ✅ PR #12 open                  | #17 |
| T4 B0 baseline                    | Daniel                              | ✅ PR #13 open                  | #18 |
| T5 Agent loop                     | Andrei & David                      | 🟡 starting point only (PR #5)  | #19 |
| T6 Literature tool                | Nick                                | ⬜                              | #20 |
| T7 Agent context + leakage review | David, Nick, Daniel                 | ⬜                              | #21 |
| T8 B3 model selection             | Andrei                              | ⬜                              | #22 |
| T9 Logs, rules, organiser         | Nick                                | ⬜                              | #23 |
| T10 B1 human track                | Daniel                              | ⬜ (open decision)              | #24 |
| T11 Agent integration + runs      | David & Andrei                      | ⬜                              | #25 |
| T12 Final test, table, figures    | Andrei                              | ⬜                              | #26 |
| T13 Colab demo + weights          | Daniel                              | ⬜                              | #27 |
| T14 Video, summary, talk          | David (video), Nick (summary, talk) | ⬜                              | #28 |

Also open from the kickoff: merge or close PRs #4, #5, #12, #13 into `dev`; decide whose hub account and API key run the agent.

## 6. Tasks

Sizes are rough: **S** ≈ 1–2 h, **M** ≈ half a day.

### T1 · Data and split · Andrei & Daniel · S · covers R3, R4, R16

**Goal:** anyone can rebuild our exact data and split from the repo, and we can show it doesn't leak. Daniel's hub work becomes a script plus a short data note: source, label mapping, damage → 255, excluded crops, why test = ids 164–170. Commit the split file, a few small sample pairs for laptop tests, and a leakage audit (no id or near-duplicate field in two sets).
**Depends on:** nothing (Daniel hands over his hub steps).

- [ ] Done when someone else regenerates the same split from the repo, and the audit result is written in the data note.

### T2 · Scoring and error maps · Andrei · S · covers R11, R12, R13

**Goal:** one tested scoring module that every track uses: IoU per phase, mIoU, precision, recall, signed and absolute fraction error, and the error map (missed vs false martensite). Built from Daniel's stand-ins. Must ignore 255 pixels and must not crash on images without martensite.
**Depends on:** T1 labels (already fixed: 0/1/255).

- [ ] Done when the module has tests on small hand-checked cases, and re-scoring B0's predictions gives the same numbers as PR #13 (if not, B0 is re-run).

### T3 · Training toolset · Daniel · ✅ done · covers R2, R9, R16

Config menu, trainer and runner, shared by B0, B1 and the agents (PR #12).

- [X] Done: tests pass; a full B0 run works on the V100.
- [ ] PR #12 merged into `dev`.

### T4 · B0 baseline · Daniel · ✅ done · covers R5, R9

B0 × 3 seeds, mean ± std. The std is our noise level (PR #13).

- [X] Done: martensite IoU 0.800 ± 0.003, fraction MAE 1.29 pp.
- [ ] PR #13 merged into `dev`.

### T5 · Agent loop · Andrei & David · M · covers R1, R7, R15, R14

**Goal:** the agent that runs a research cycle by itself: look at results and error maps → research → propose one change → run it → keep or revert → log. It must:

- call LLMs only through LangChain;
- use the same run tool B1 uses, within the same budget;
- log every try, including failed ones, with hypothesis, sources, decision and LLM usage;
- tell a crashed run apart from a bad segmentation result;
- survive a crash and resume without repeating tries;
- accept only proposals within the menu, and cite only papers it actually read.
  How to build it is up to the owners. Start from PR #5.
  **Depends on:** T3 (run tool); T6 and T7 for the real runs.

- [ ] Done when a few tries run end to end (fake runner is fine) with one real LLM call, writing complete log rows.

### T6 · Literature tool · Nick · S–M · covers R2, R10, R9

**Goal:** the agent can search papers and read what's accessible (abstract, full text where open) **by itself**. The tool must:

- **work as a tool of a LangChain agent**;
- record what was actually read, so every cited source can be checked;
- give every track the same literature access.
  **Leakage rule:** no pre-picked paper list, no hints about what works. A switch to turn literature off (for an ablation) is nice to have.
  **Depends on:** nothing (T5 only needs to know how to call it).

- [ ] Done when a LangChain agent calls it, gets real results, and the "what was read" record is filled.

### T7 · Agent context and leakage review · David, Nick & Daniel · S · covers R9, R6, R7

**Goal:** the briefing every track starts from, free of leakage.

- **Task card (Nick & Daniel):** objective, material, labels, metrics, keep rule, menu, budget, B0 config and scores. **The same file is B1's briefing.**
- **How-to-work context (David):** general research method only: one hypothesis per try, read the error map first, cite only what you read, don't chase changes below seed noise, watch for metric gaming.
- **Leakage review (Nick):** every "yes" gets removed:
  - [ ] Does it say which setting or architecture works for this steel?
  - [ ] Does it name papers to read?
  - [ ] Does it contain anything learned from our own runs beyond B0's scores?
  - [ ] Is something task-specific outside the task card (which B1 gets too)?
    **Depends on:** T4 (B0 numbers).

- [ ] Done when the files are merged, Nick signed off the review, and Daniel confirms B1 starts from the same task card.

### T8 · B3 model selection · Andrei · S · covers R8, R14

**Goal:** in B3 the main agent chooses or switches the LLM for each task (e.g. reading papers, analysing error maps, proposing a change). It chooses from task needs, observed response quality, failure history, latency and cost. Every choice is logged: model, **rationale**, calls, tokens, time. B2 uses one model for everything, through the same code path. How the choice is made is up to the owner.
**Depends on:** T5.

- [ ] Done when a B3 test run shows at least two different models chosen with logged reasons, and B2 runs with one model through the same code.

### T9 · Logs, rules, organiser contact · Nick · S · covers R14, R4, R15

- [ ] Send the organiser questions (section 9) to Heeju Ahn and post them on Slack.
- [ ] Create the setup-hours log (date, person, hours, task, what was built). Ask everyone to fill it after each block.
- [ ] Add the experiment rules (section 3, plus "only the final-test step reads the test set") to CLAUDE.md.
- [ ] Create the summary skeleton: steel story, method, four tracks, results table placeholder, limitations.

### T10 · B1 human track · Daniel · S · covers R6, R10, R14 · ⚠ open decision

**What the proposal requires:** a researcher, **without an agent**, reviews literature, chooses architecture and settings, runs the code, interprets results and picks the next experiment. It runs under the same split, B0 information, evaluation rules, compute and literature access, and records the human time and the references used.
**One lightweight way:** Daniel does a few tries (as many as the agents get, if time allows) from the task card, through the same run tool. Before each run he writes the hypothesis and source; he logs his minutes (thinking, reading, analysis, not GPU waiting).
**Open:** whether we must do B1, how many tries, and whether the paper's own nnU-Net result can serve as a researcher-led reference instead. Asked to the organiser (section 9); decide as a team if no answer comes.
**Depends on:** T4, T7 task card.

- [ ] Done when the agreed number of B1 tries is logged, each with a hypothesis, sources and human minutes, **or** the team has decided and documented a reduced B1.

### T11 · Agent integration and runs · David & Andrei · M · covers R7, R8, R9, R14

**Goal:** B2 and B3 run on the hub with real tools and the real budget, unattended where possible (overnight for B2). Smoke-test one short try first. Then run each track; re-seed each track's best config if GPU time allows. The API key stays out of the repo.
**Depends on:** T5, T6, T7 (reviewed), T8 for B3.

- [ ] Done when B2 and B3 each have their tries logged (or a documented reason for fewer), with LLM usage and cost.

### T12 · Final test, results table, figures · Andrei · M · covers R4, R11, R12, R13, R14, R15

**Goal:**

- score the selected config of each track on the 7 test images, **exactly once**;
- build the results table: accuracy, fraction error, human hours, GPU hours, LLM cost, setup hours;
- make the figures: one field side by side (SEM, ground truth, B0, best, error map), score over tries per track, cost vs quality.
  Report mean ± std where we have seeds, and mark differences below 2 × B0 std as "within noise". Build the figure code early on validation outputs.
  **Depends on:** all tracks finished (T4, T10, T11).

- [ ] Done when the final-test results and figures are on `dev` in time for the presentation (Thu 15:00) if possible, and final for the submission.

### T13 · Colab demo and weights · Daniel · S · covers R16, R19

**Goal:** anyone can run our best model on free compute: weights published (e.g. as a GitHub Release), and a notebook that downloads them plus sample images, predicts, and shows the error map and martensite fraction. No API key, no hub. README explains how to run; license added.
**Depends on:** T4 (B0 weights first), later the best weights.

- [ ] Done when "Run all" works on a fresh Colab runtime.

### T14 · Video, summary, talk · David (video), Nick (summary + talk) · M · covers R17, R18, R20, R19

- [ ] Summary (Nick): framing, method, four tracks, results table, what the agent changed and why, setup vs recurring effort, limitations (fixed menu, one dataset, our own split, few tries).
- [ ] Talk, 2–3 min at TU Wien (Nick leads, everyone presents their part).
- [ ] Video, ~2 min (David): story plus real results and a recording of the agent's log.
- [ ] Submitted before Fri 05:59 Vienna: video link, summary link, public repo.

### Stretch (only if ahead)

- [ ] Live view of the agent's log for the video (David).
- [ ] B2 without the literature tool: does research actually help?

## 7. Coverage: requirement → tasks

| Req                             | Covered by                                   |
| ------------------------------- | -------------------------------------------- |
| R1 agentic system               | T5                                           |
| R2 tools                        | T3, T6 (inspection and visualisation via T2) |
| R3 data                         | T1                                           |
| R4 test-set rule                | T1, T9, T12                                  |
| R5 B0                           | T4                                           |
| R6 B1                           | T10, T7                                      |
| R7 B2                           | T5, T7, T11                                  |
| R8 B3                           | T8, T11                                      |
| R9 comparable conditions        | T3, T4, T6, T7, T11                          |
| R10 literature-linked decisions | T6, T10                                      |
| R11 segmentation metrics        | T2, T12                                      |
| R12 phase-fraction metrics      | T2, T12                                      |
| R13 visual error analysis       | T2, T12                                      |
| R14 efficiency + setup effort   | T5, T8, T9, T10, T11, T12                    |
| R15 experiment log              | T5, T9, T12                                  |
| R16 reproducibility             | T1, T3, T13                                  |
| R17 video                       | T14                                          |
| R18 summary                     | T14                                          |
| R19 public repo, Colab demo     | T13, T14                                     |
| R20 local presentation          | T14                                          |

## 8. Dependencies and timeline

```mermaid
flowchart TD
    T1["T1 Data + split<br/>Andrei & Daniel"] --> T2["T2 Scoring<br/>Andrei"]
    T3["T3 Training toolset<br/>Daniel ✅"] --> T4["T4 B0 baseline<br/>Daniel ✅"]
    T2 -.->|"re-check B0"| T4
    T4 --> T7["T7 Task card + context + leakage review<br/>David, Nick, Daniel"]
    T3 --> T5["T5 Agent loop<br/>Andrei & David"]
    T6["T6 Literature tool<br/>Nick"] --> T11
    T5 --> T8["T8 B3 model selection<br/>Andrei"]
    T5 --> T11["T11 Agent runs B2 + B3<br/>David & Andrei"]
    T7 --> T11
    T8 --> T11
    T7 --> T10["T10 B1 human track<br/>Daniel"]
    T9["T9 Logs, rules, organiser<br/>Nick"] --> T12
    T10 --> T12["T12 Final test + figures<br/>Andrei"]
    T11 --> T12
    T4 --> T13["T13 Colab demo + weights<br/>Daniel"]
    T12 --> FREEZE{{"Results ready (aim before Thu 15:00)"}}
    T13 --> FREEZE
    FREEZE --> T14["T14 Video, summary, talk<br/>David, Nick"]
    classDef done fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#ffd54f,stroke:#b8860b,color:#000
    class T3,T4 done
    class FREEZE gate
```

Timeline from now. One GPU job at a time; the agent runs B2 overnight if the smoke test passes by ~01:30. If not, B2 and B3 both run Thursday morning with fewer tries (minimum 2).

```mermaid
gantt
    title Wed 16 Dec 21h45 to Fri 18 Dec 06h00 (Vienna)
    dateFormat YYYY-MM-DD HH:mm
    axisFormat %a %H:%M
    section Andrei
    T1 data and split with Daniel :a1, 2026-12-16 21:45, 2026-12-16 23:00
    T2 scoring :a2, 2026-12-16 23:00, 2026-12-17 00:30
    T11 smoke test and start B2 :a3, 2026-12-17 00:30, 2026-12-17 01:30
    T8 B3 model selection :a4, 2026-12-17 07:00, 2026-12-17 08:30
    T12 figure code :a5, 2026-12-17 08:30, 2026-12-17 10:45
    T12 final test and table :crit, a6, 2026-12-17 10:45, 2026-12-17 11:45
    section David
    T5 agent loop with Andrei :v1, 2026-12-16 21:45, 2026-12-17 00:30
    T7 how-to-work context :v2, 2026-12-16 22:30, 2026-12-16 23:30
    T11 smoke test and start B2 :v3, 2026-12-17 00:30, 2026-12-17 01:30
    T11 check B2 and start B3 :v4, 2026-12-17 07:00, 2026-12-17 08:30
    T14 video :v5, 2026-12-17 12:00, 2026-12-17 15:00
    section Nick
    T9 organiser questions :n1, 2026-12-16 21:45, 2026-12-16 22:15
    T6 literature tool :n2, 2026-12-16 22:15, 2026-12-17 00:30
    T7 task card review and leakage review :n3, 2026-12-17 00:30, 2026-12-17 01:15
    T9 logs rules summary skeleton :n4, 2026-12-17 07:00, 2026-12-17 08:30
    Summary draft and talk outline :n5, 2026-12-17 08:30, 2026-12-17 12:00
    T14 summary and talk :n6, 2026-12-17 12:00, 2026-12-17 15:00
    section Daniel
    T7 task card draft :d1, 2026-12-16 21:45, 2026-12-16 22:30
    T1 handover to Andrei :d2, 2026-12-16 22:30, 2026-12-16 23:00
    T10 B1 first tries :d3, 2026-12-16 23:00, 2026-12-17 00:30
    T10 B1 last tries :d4, 2026-12-17 07:00, 2026-12-17 08:30
    T13 Colab demo and weights :d5, 2026-12-17 08:30, 2026-12-17 11:30
    section GPU
    B1 first tries :g1, 2026-12-16 23:00, 2026-12-17 00:30
    B2 agent run overnight :crit, g2, 2026-12-17 01:30, 2026-12-17 04:00
    B1 last tries :g3, 2026-12-17 07:00, 2026-12-17 08:30
    B3 agent run and re-seeds :crit, g4, 2026-12-17 08:30, 2026-12-17 10:45
    Final test on 7 images :crit, g5, 2026-12-17 10:45, 2026-12-17 11:00
    section Team
    Results ready for presentation :milestone, m1, 2026-12-17 12:00, 0m
    Presentation at TU Wien :p1, 2026-12-17 15:00, 2026-12-17 18:00
    Finish and submit video summary repo :s1, 2026-12-17 18:00, 2026-12-18 02:00
    Submission closes :milestone, m2, 2026-12-18 05:59, 0m
```

## 9. Open decisions and questions

**For the organiser (Heeju Ahn; Nick sends, T9):**

1. Where is the prepared 143/20/7 subset? Until it arrives we use our own reconstruction from Zenodo (test = paper ids 164–170). Is that acceptable?
2. The archive has a damage class. Is mapping it to 255 (ignore) right?
3. Is there a reference B0 configuration we should use?
4. **Is B1 required, and in what form?** Is a small number of researcher-led tries by one team member enough? Can the paper's nnU-Net result count as a researcher-led reference?
5. How should "researcher effort" be measured (minutes per try, interventions, both)?
6. Is a fixed menu of settings for the agent acceptable, given the proposal says the architecture is not restricted?

**For the team:**

- [ ] **B1:** do it, a reduced version, or report it as a limitation (see T10).
- [ ] **Keep threshold:** 0.005 IoU is just below seed noise (0.006). Raise it to 0.006, as Daniel proposes?
- [ ] **Tries per track:** 6 planned, minimum 2. Fix the number before the agents start.
- [ ] **Hub account and API key** for the agent runs (David holds the credits; the key never goes in the repo).
- [ ] **B3 model pool:** Claude models only, or other providers too (needs another key)?
- [ ] **Stretch:** live view of the agent and the literature ablation, yes or no.
