# Challenge 1.21: what the framing actually is

Our questions about challenge 1.21, each followed by how the challenge is really framed. Written Dec 16, 2026, from the proposal ([topic/github/proposal.md](../topic/github/proposal.md)), the dataset paper ([topic/paper/](../topic/paper/README.md)) and our team discussion.

---

### Q1. Is the goal to build the best steel segmentation model?

**No.** The goal is a **scientific experiment about AI agents**: can an LLM agent do the research work of an ML researcher (search literature, design a model, train it, analyse the errors, improve it), and how does it compare with a human doing the same work?

The steel model is a by-product. The core result is a **comparison table**:

| | martensite IoU | martensite-fraction error | human hours | GPU hours | LLM $ |
|---|---|---|---|---|---|
| B0 common baseline | | | | | |
| B1 human researcher | | | | | 0 |
| B2 agent, one LLM | | | | | |
| B3 agent, LLM picked per task | | | | | |

> **Aha:** we are not judged on having the best model. We are judged on the *measured comparison* and what it tells us.

### Q2. So is our job just to run an agent and look at the result? What do we actually build?

**No ready-made agent does this. We build one, and that is our main product.** What we hand in:

**1. An agentic system**
- A backend that makes the LLM API calls and runs the agent loop: propose → train → evaluate → analyse → propose again.
- The agent's **tools**: `train(config)`, `evaluate()` (per-phase IoU, martensite-fraction error, error maps), and a **literature research tool** it uses to find and read papers itself.
- Its **harness**: prompts, memory (the logbook), budget limits, LLM routing for B3, and logging of every call (tokens, $, time).
- Possibly a **user interface where you watch the agent work**: what it reads, what hypothesis it formed, which experiment is running, how the score moves. Good material for the 2-minute video.

**2. Results from running that system:** the B0–B3 table, error maps, and the agent's logbook showing *why* it made each change.

**3. A documented preparation phase.** We put real manual work into building the system, and it is part of the result (Q3).

> **Aha:** the deliverable is a working agentic system **plus** evidence of how well it works. Not "a model", and not "we pressed run".

### Q3. What manual work goes into the agent beforehand, and is that allowed?

**Yes, it is allowed and necessary, and it is part of what we report.** Before the agent runs, we:
- build and test the tools (data loading, training, scoring, error maps);
- write the harness and the loop;
- give it **context on how to work**: how to use the tools, how to read an error map, how to form one hypothesis and change one thing, how to cite only what it actually read;
- connect the **research tool**, so it can search and read papers on its own.

This preparation is the **setup effort**. The proposal requires recording it separately from the running cost ("record setup effort separately from recurring work"), so we log our hours on it.

**The line we must not cross** is Q4: we teach the agent *how to do research*, never *what the answers are*.

### Q4. If I choose the papers, tools, skills and best practices, and Claude Code researches them for me beforehand… haven't I done the research myself?

**Yes, and this is the hidden trap.** If the agent's context contains answers for DP800 ("use Dice+CE", "don't downsample 7 times", "skip morphological closing", "here are the 5 right papers"), the agent isn't researching. It's executing *our* research. B2 would then measure our preparation, not the agent's ability.

This is **leakage**: human knowledge getting into the agent through its prompt. The proposal guards against it by requiring **the same B0 information and literature access for every condition**. The agent may only know what the human in B1 knows at the start. That is also why **the agent searches papers itself** instead of getting a curated reading list.

**The test that tells a legitimate agent from a pre-loaded one:**

> Would the same agent, with the same context, work on a *different* segmentation task without us redoing the research?

| Legitimate (how to work) | Leakage (task answers) |
|---|---|
| how to use the tools | a pre-chosen architecture for this steel |
| how to read an error map | "for DP800, missed islands are fixed by X" |
| one hypothesis, one change at a time | tuned hyperparameters copied from our own runs |
| search literature, cite only what was actually read | a curated list of "the right papers" for DP800 |
| avoid overfitting the 20 validation images | knowledge from peeking at the test set |

> **Gotcha, exactly what didn't make sense before:** "I prepare everything, the agent runs it, I get a good model, end of story" *is* circular. The challenge only makes sense if the agent's context holds **general methods**, and if we measure what the agent adds **beyond** what we gave it.

### Q5. Wouldn't it be simpler to train a good model by hand? Why build an agent at all?

**For one task, yes.** That is **B1**, one arm of the experiment. Two things still make the challenge make sense.

**1. The steel task is a test track, not the destination.** DP800 was picked **because its answer is known** (the paper reached 90.3% martensite Dice), so you can measure how well an agent does. Like testing a self-driving car on a known track: nobody cares about the track itself.

**2. The agent only has value if it is general, which is Q4.** Materials labs have hundreds of such tasks, and each one needs an ML person for days today. An agent that does *real* research, with no answers baked in, can be reused on the next task without being rebuilt. A pre-loaded agent cannot.

That reuse is what makes the cost logic work:

```
Human, per task:  [■■■■■ 2 days]  [■■■■■ 2 days]  [■■■■■ 2 days] ...
Agent:            [■■■■■■■■■■ build once] [■ 1h] [■ 1h] [■ 1h] ...
```

- For one task, building the agent costs *more* than doing it by hand.
- It pays off only through reuse, and reuse works only if there is no leakage.
- An honest result could be: *"B2 reached X% of B1's accuracy with Y% of the human time per run, plus Z hours of one-time setup; break-even after about N tasks."*
- The proposal accepts *"better accuracy, similar accuracy with less human work, or a clear cost–quality tradeoff"*. **The agent does not have to win.**

> **Aha:** leakage and cost are the same argument. No leakage → general agent → reusable → worth the setup cost.

### Q6. So there are many tasks like this, and the agent researches and builds a model for each?

**That's the vision. Two corrections:**
- **The hackathon has only DP800.** Other tasks are future work. The proposal says transferability "must be demonstrated in follow-up work".
- **The data structures differ.** Another steel with more phases has the same format (image + pixel mask). **EBSD** (orientation data), **STEM** (atom coordinates) and **AFM** (height maps) do not, and each needs its own tools and metrics.

**What is shared is the research loop**, not the data format:

> inspect data → search literature → design → train → analyse errors → hypothesis → change one thing → repeat

> **Aha:** the agent is general in *how it researches*. The tools are swapped per task. That is the proposal's "main agent + replaceable CNN research module".

### Q7. Won't it cost 100€ per prompt?

**Not if it's designed with limits.** Rough numbers, using our notes on Opus pricing ([tools/claude-api.md](../tools/claude-api.md)):
- One proposal call: about **$0.04**. Twenty tries: under $1.
- Reading 10 full papers: about **$1–2**.
- **The real danger is a free-running agent** that loops 100+ steps and **re-sends its whole growing history every step**. Each call is bigger than the last, so cost grows roughly with the *square* of the number of steps. That is how you get to 100€.

**Three techniques keep it cheap:**

**1. Prompt caching.** The fixed part of each call (system prompt, tool definitions, the "how to work" context from Q3) is identical every time. The API can cache it, and cached input is billed at a fraction of the normal price and processed faster. Put the fixed parts first and the changing parts last, so the cache hits.

**2. Context compression: don't send the whole history.** Each call gets a **compact current state** instead of the full transcript:
- the **logbook** as a short table, one row per experiment: idea → source → change → scores;
- the current best config;
- a short summary of the latest error analysis.

Papers are read **once**, and the agent writes short notes on them. Later calls get the notes, not the full text again.

**3. Compact tool outputs.** `evaluate()` returns a few numbers plus one error map, not thousands of lines of training logs.

Plus simple limits: a step limit, a fixed number of tries per track, and a cheap model (Haiku) for routine jobs like summarising.

> **Aha:** the scarce resource is **GPU runs, not tokens**. Spend tokens on reasoning, keep the context small, and treat every `train()` call as precious.

### Q8. What is Paper2Agent, and what can we take from it?

**What it is.** Normally, using a method from a paper is painful: find the code, install it, work out the inputs and how to call it. Paper2Agent (Miao et al., Stanford, *Nature* 658, Oct 2026, [doi:10.1038/s41586-026-11044-y](https://doi.org/10.1038/s41586-026-11044-y)) automates that. It is a pipeline, itself built with Claude Code, that takes **a paper plus its GitHub code** and turns it into a **plugin for an AI assistant** (technically an MCP server). After that, you can ask Claude Code in plain language: *"apply this paper's method to my data"*.

The plugin contains three things:
- **Tools:** the paper's methods as ready-to-call functions. For example, AlphaGenome's "predict the effect of this DNA mutation" becomes `score_variant()`.
- **Resources:** the paper text, the code link, the datasets.
- **Recipes:** step-by-step workflows from the paper, e.g. "first filter, then normalise, then cluster".

**The important part is how it builds the tools.** A **testing agent** runs every extracted function and checks that it reproduces the numbers reported in the paper. Functions that keep failing are thrown out. Those that pass are **locked**, so the AI can call them but can't change them.

**Results:** about 45 min and $14 per paper. The resulting agent answered questions far better than Claude Code given the raw repository (98.7% vs 82.7%), and was faster and about half the cost per question.

**Ideas we take from it:**
1. **Tested, locked tools beat letting the LLM write code.** Our `train()` and `evaluate()` should be fixed, tested functions the agent calls, not code it rewrites. That is published evidence for option A (Q9), and it helps keep costs down (Q7).
2. **Test the tools against known numbers before the agent touches them.** Before any agent run, B0 must give sensible scores, and the scoring script must match hand-computed IoU on a toy example.
3. **"Recipes" are their version of our general "how to work" context.** They encode a *workflow*, not answers. That is the legitimate side of Q4.
4. **Copy their evaluation format:** several repeated runs, mean ± error bars, accuracy and cost reported separately. That is exactly the shape of our B0–B3 comparison.
5. **The gap they leave is our contribution.** Paper2Agent *applies* existing methods. The authors say open-ended research reasoning stays with humans. We test whether an agent can *improve* a method.

> **Pitch line:** *"Paper2Agent made methods executable; we test whether an agent can improve them."*

### Q9. Should the agent write code freely (like [agentic-python-coder](https://github.com/szeider/agentic-python-coder)) or pick from fixed options (`scripts/agent_loop.py` on `feat/agent-loop`)?

| | **A: config picker** | **B: free coder** |
|---|---|---|
| fit with the proposal | partial (the proposal allows free architecture changes) | full |
| cost / risk | cheap, predictable | expensive, can crash, hard to reproduce |
| fair vs B1 | easy (same menu, same tries) | harder |
| doable in 1.5 days | yes | risky |

**Suggestion:** use A, with a few bigger options such as encoder choice, and name the restriction as a limitation. Paper2Agent supports A. B is a natural follow-up after the hackathon.

### Q10. How does this map to enterprise agents (Copilot Studio / Foundry / Agents SDK)?

| Enterprise | Here |
|---|---|
| instructions | system prompt: role, objective, rules, "how to work" |
| knowledge | **not a curated set of papers** (that would be leakage, Q4). The agent finds papers itself through the research tool. Its fixed knowledge is the data description, B0's results, and **its own logbook** |
| tools / actions | `train`, `evaluate`, `search_papers` / `read_paper`, `inspect_images` |
| connected agents | main agent → CNN research module |
| model choice per agent | **B3** |
| telemetry | a required deliverable: tokens, $, latency per call |

The differences: tool calls take 10–60 minutes, the agent runs for hours with no user in the loop, and the outcome is evaluated scientifically.

### Q11. So where is our value?

**In designing the agentic system and the experiment around it.** The design choices are the **independent variables** of a small study, for example:
- literature tool on vs off: does research actually help?
- error-map images vs numbers only
- one LLM vs routed (B2 vs B3)

---

### Still open (ask the organiser or decide as a team)

- **Organiser:** where is the 143/20/7 subset; what happened to the damage class; is there a reference B0; how should "researcher effort" be measured; is a fixed search space (option A) acceptable?
- **Team:** option A or B; budget per track (tries, GPU hours, $); which literature tool; which LLMs B3 chooses between; whether B1 may use AI assistance; whether we build the live UI.
