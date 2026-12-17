# Tool scout 1.21, part 3: research-agent loops and multi-LLM routing

Researched 15 Dec 2026 with WebSearch and WebFetch only. Nothing was installed, cloned or run.
Star counts are what the GitHub page showed on 15 Dec 2026. GitHub pages did not show last-commit dates to the fetch tool, so "last activity" uses the newest dated item I could read.

## Bottom line

Keep the team's own simple loop. No framework found fits B0 to B3 with CLI subscriptions, per-call logging and a custom PyTorch script better than about 150 lines of their own Python. Build that loop on top of the CLIs' own JSON output, and borrow specific parts listed at the end.

## 1. The LLM call layer (this is what makes B2 and B3 work on subscriptions)

### Claude Code headless: `claude -p` (ADOPT)
- Docs: https://code.claude.com/docs/en/headless.md (read 15 Dec 2026)
- Run: `claude -p "<prompt>" --output-format json`. Other flags read on that page: `--allowedTools "Read,Edit,Bash"`, `--permission-mode acceptEdits|auto|dontAsk`, `--permission-prompts none`, `--json-schema '<schema>'` (answer lands in `structured_output`), `--append-system-prompt`, `--resume <session_id>`, `--continue`, `--max-budget-usd`, `--agents '<json>'`, `--mcp-config`, `--bare`.
- JSON result fields shown: `type`, `subtype`, `total_cost_usd`, `is_error`, `duration_ms`, `num_turns`, `result`, `session_id`, plus a per-model cost breakdown and `usage`.
- Retries: with `--output-format stream-json --verbose`, each retry emits a `system/api_retry` event with `attempt`, `max_retries`, `retry_delay_ms`, `error_status`, `error`. Count these for the "retries" column.
- Cost fields: per https://code.claude.com/docs/en/agent-sdk/cost-tracking.md, `total_cost_usd` and `costUSD` are client-side estimates, not billing. `usage` excludes subagents. `modelUsage` (TS) / `model_usage` (Python) includes subagents, per model, with `inputTokens`, `outputTokens`, `cacheReadInputTokens`, `cacheCreationInputTokens`, `costUSD`. Read output tokens from the result message, because per-step `output_tokens` is a placeholder.
- Access: IMPORTANT. `--bare` does NOT use the claude.ai subscription login and needs `ANTHROPIC_API_KEY` (headless page). Plain `claude -p` without `--bare` uses the normal login. So: do not use `--bare` until API credits arrive. On a subscription, `total_cost_usd` is a notional list-price figure, which is still fine to log as "estimated cost".
- Safety: without `--bare`, `-p` runs project hooks and `.mcp.json` servers with no trust prompt (warning on the headless page). Run it in the project folder only.
- Per-task model choice for B3: subagent files take `model: sonnet | opus | haiku | fable | <full id> | inherit` and `effort: low..max` (https://code.claude.com/docs/en/sub-agents.md). The `--agents` flag takes the same as JSON for one session. A top-level `--model` flag: not verified (I did not open the CLI reference).
- Adapt effort: 1 to 2 h for a `call_llm(role, prompt)` wrapper that shells out and appends one JSONL row.

### Claude Agent SDK (BORROW the docs, do not depend on it)
- Docs: https://code.claude.com/docs/en/agent-sdk/overview.md (read 15 Dec 2026). Install command: not verified (quickstart not opened).
- The overview says third-party developers may not offer claude.ai login in products built on the SDK and points to API-key auth. For a student team running it on their own machines this is a grey area. `claude -p` as a subprocess gives the same loop and the same usage fields with no such question, so use that.

### Codex CLI: `codex exec --json` (ADOPT for the GPT model)
- Docs: https://learn.chatgpt.com/codex/non-interactive-mode (read 15 Dec 2026)
- `codex exec "<task>"`, `--json` turns stdout into JSONL events. A `turn.completed` event carries `usage` with `input_tokens`, `cached_input_tokens`, `output_tokens`, `reasoning_output_tokens`. `-o/--output-last-message <path>`, `--output-schema ./schema.json`, `--sandbox workspace-write` (default is read-only), `--ephemeral`.
- Access: reuses the saved CLI login by default. The docs prefer API keys for automation and warn against ChatGPT-managed auth in CI for public repos. Local use on a laptop is fine; never commit `~/.codex/auth.json`.
- No cost field. Compute cost yourself from tokens and a price table, and label it "estimated".
- `-m` model flag: not on that page (the AGENTS.md command uses `-m`, so it exists, but I did not read it in docs).

### Gemini CLI: `gemini -p ... --output-format json` (ADOPT for Gemini)
- Docs: https://geminicli.com/docs/cli/headless.md (read 15 Dec 2026)
- JSON has `response`, `stats` ("token usage and API latency metrics"), optional `error`. Exact `stats` sub-fields are not on that page. Third-party guides show `stats.models.<name>.tokens.*`; treat as unverified and inspect one real output first.

## 2. Autonomous ML research / experiment agents

| Name | Repo | Stars (15 Dec 2026) | Licence | LLM access | Verdict |
|---|---|---|---|---|---|
| autoresearch | https://github.com/karpathy/autoresearch | 102k, 14.0k forks | MIT (page) | Any coding agent, "Claude/Codex or whatever you want" | Borrow the pattern |
| Deep Researcher Agent (auto-deep-researcher-24x7) | https://github.com/Xiangyue-Zhang/auto-deep-researcher-24x7 | 1.1k | Apache-2.0 | API key, or `claude_cli` / `codex_cli` on subscription | Borrow, maybe adopt |
| CORAL | https://github.com/Human-Agent-Society/CORAL | 1.2k | Apache-2.0 | Drives Claude Code, Codex, OpenCode etc. (each logged in separately) | Borrow ideas |
| AIDE ML | https://github.com/WecoAI/aideml | 1.7k | MIT | API keys (OpenAI, Anthropic, Gemini, OpenRouter) or local OpenAI-compatible | Borrow ideas, skip running |
| AI Scientist v2 | https://github.com/SakanaAI/AI-Scientist-v2 | 7.6k | AI Scientist Source Code License (RAIL derivative) | OpenAI / Gemini keys, Claude via AWS Bedrock | Skip |
| Agent Laboratory | https://github.com/SamuelSchmidgall/AgentLaboratory | 6.0k | MIT | OpenAI or DeepSeek backends | Skip |
| OpenHands | not opened | not verified (third-party: ~84k, Aug 2026) | MIT (third-party) | not verified | Skip |

### karpathy/autoresearch
- What: agent edits one file (`train.py`), trains for a fixed 5-minute budget, keeps the change if `val_bpb` improves, otherwise reverts. Human edits `program.md` (the agent's instructions). About 12 experiments per hour per README.
- Run (README): `uv sync`, `uv run prepare.py`, `uv run train.py`, then start any coding agent with "Hi have a look at program.md and let's kick off a new experiment!". README says to disable all permissions.
- Released 7 Mar 2026 (third-party reports). Licence: GitHub page shows MIT; one third-party source said no LICENSE file earlier, so recheck before copying text.
- Cost per run: not stated in README.
- Adapt: 1 to 3 h. Write a `program.md` for the U-Net task, make the training script honour a fixed time budget, print one metric line (val Dice/IoU).
- Safety: the agent runs code with all permissions off. No sandbox.
- Verdict: borrow. This is the team's plan already, written down well. Copy the `program.md` + single editable file + fixed budget + keep/revert design.

### Deep Researcher Agent (Xiangyue-Zhang/auto-deep-researcher-24x7)
- What: THINK, run, REFLECT loop over an existing project with a Leader-Worker design. Paper: https://arxiv.org/html/2604.05854
- Install (README): `git clone ...`, `pip install -r requirements.txt`, `python install.py`, `python -m core.loop --check`. Run: `python -m core.loop --project ~/my-first-experiment --gpu 0 --max-cycles 5`, or `/auto-experiment --project ... --gpu 0` inside Claude Code.
- Access: `anthropic` / `openai` API keys, or `claude_cli` / `codex_cli` on a logged-in subscription (codex_cli is leader-only).
- Points at existing code through `PROJECT_BRIEF.md` ("Training script: finetune.py (already exists)"). Writes an experiment ledger `workspace/experiments.jsonl` with hypothesis, metrics, outcome per cycle.
- Cost: self-reported "about $0.08 per 24-hour cycle", no method given. No per-call token logging.
- Safety: no container. Path guards and protected files only.
- Last dated item 2026-06-03 changelog. 20 commits.
- Adapt: 3 to 6 h, plus adding per-call logging and the reference/hypothesis link fields. No Gemini backend.
- Verdict: borrow (PROJECT_BRIEF.md, experiments.jsonl ledger, `claude_cli` subprocess backend). Adopting it is possible but its per-call logging gap means the team writes the same wrapper anyway.

### CORAL (Human-Agent-Society/CORAL)
- What: "open-source autoresearch" that runs coding agents (Claude Code default, Codex, OpenCode, Cursor Agent, Kiro, DeepSeek Harness, Pi) against a grader, with shared knowledge and multi-agent evolution. COLM 2026.
- Install (README): `curl -fsSL https://raw.githubusercontent.com/Human-Agent-Society/CORAL/main/install.sh | sh`, then `coral init my-task`, `cd my-task && coral start -c task.yaml`.
- Existing code is copied into `seed/` and a grader is written for your metric (`grader.entrypoint` in `task.yaml`).
- Token or cost logging: not mentioned. Gemini: not listed.
- Safety: Docker session runs agents as an unprivileged user. On host it is opt-in (`agents.isolate_user`). Cannot itself run inside Docker.
- Adapt: 4 to 8 h (grader packaging, JupyterHub without Docker is a question). Install is curl-to-shell.
- Verdict: borrow ideas (grader kept away from the agent so it cannot game the metric). Too much setup for 2 days.

### AIDE ML (WecoAI/aideml)
- What: LLM-guided tree search over whole solution scripts. Paper https://arxiv.org/abs/2502.13138. Used inside MLE-bench and AI Scientist v2.
- Install/run (README): `pip install -U aideml`, `aide data_dir="..." goal="..." eval="..."`. Options `agent.code.model` (default `o4-mini`), `agent.steps` (default 20), `agent.search.num_drafts` (default 5).
- Access: API keys only (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or OpenAI-compatible local base URL). No CLI subscription path.
- Writes its own solution from the data and goal. README does not describe starting from an existing training script.
- Safety: runs generated code in a subprocess with a 120 s limit per program and strips API keys from its env. No sandbox described. 120 s is far too short for U-Net training on a V100.
- Cost: no dollar figure in README.
- Verdict: borrow the "draft, debug, improve" tree idea for the write-up. Skip running.

### AI Scientist v2 (SakanaAI)
- Install (README): conda env, pytorch, poppler, chktex, `pip install -r requirements.txt`. Run `python launch_scientist_bfts.py --load_ideas ... --load_code --add_dataset_ref --model_writeup ... --num_cite_rounds 20`.
- Cost (README FAQ): about $15 to $20 per run for experiments with Claude 3.5 Sonnet, plus about $5 for writing.
- Input is a Markdown topic file turned into ideas. Goal is a paper. Not built for "improve this U-Net".
- Safety: README warns it executes LLM-written code and says to run it in a sandbox such as Docker.
- Licence requires disclosing AI use in resulting manuscripts.
- Independent evaluation of v1 (Beel, Kan, Baumgart, arXiv 2502.14297, SIGIR Forum 2025): 5 of 12 proposed experiments (42%) failed from coding errors, others gave flawed results.
- Verdict: skip. Wrong goal, paid keys, half a day to install.

### Agent Laboratory (SamuelSchmidgall)
- Install (README): `git clone`, venv, `pip install -r requirements.txt`, `python ai_lab_repo.py --yaml-location "experiment_configs/MATH_agentlab.yaml"`, `--llm-backend="gpt-4o"`.
- Backends: OpenAI o1/o1-mini/o1-preview/gpt-4o/o3-mini, DeepSeek. Cost per workflow from project page https://agentlaboratory.github.io: $2.33 (gpt-4o), $7.51 (o1-mini), $13.10 (o1-preview), at 2025 prices.
- Safety: README says nothing about sandboxing.
- Verdict: skip. Paper-writing pipeline, API keys only, no Claude CLI.

### OpenHands
- Not opened. Third-party sources (Aug 2026) report ~84k stars, MIT, and a headless CLI `openhands --headless -t "task"` with `--json`. General coding agent, overlaps with Claude Code itself. Verdict: skip, not verified.

### Other 2026 newcomers seen but not opened
AutoResearchClaw (https://github.com/aiming-lab/AutoResearchClaw, idea-to-paper, v0.5.0 19 May 2026 per search snippet), autoscientist (https://github.com/Phoenix4102/autoscientist, small, commit 11 Dec 2026 per snippet). Not verified.

## 3. Routers, gateways and LLM logging

| Name | Repo | Stars | Licence | Access | Verdict |
|---|---|---|---|---|---|
| LiteLLM | https://github.com/BerriAI/litellm | 65.1k | LICENSE linked, type not shown on page, enterprise parts commercial | API keys. Can sit in front of Claude Code / Codex as a gateway, but that means API billing | Skip |
| Langfuse | https://github.com/langfuse/langfuse | 38.6k | MIT except `ee` folders | Self-host with Docker or free cloud tier | Optional, skip for 2 days |
| RouteLLM | https://github.com/lm-sys/RouteLLM | 5.8k | Apache-2.0 | API keys, OpenAI key needed for embeddings in `mf` router | Skip |
| OpenRouter, Portkey, Helicone | not opened | not verified | not verified | Paid API gateways (general knowledge, not verified) | Skip |

- LiteLLM install (README): `uv add litellm`; proxy `uv tool install 'litellm[proxy]'`. Security: two malicious PyPI releases in 2026. 1.82.7 and 1.82.8 on 24 Mar 2026 (https://simonwillison.net/2026/Mar/24/malicious-litellm/, https://www.openwall.com/lists/oss-security/2026/03/24/6) and 1.107.0 on 21 Oct 2026 (https://www.stepsecurity.io/blog/litellm-1-107-0-compromised-pypi-backdoored-wheels-credential-stealer). If ever used, pin a known-clean version.
- Langfuse self-host (README): `git clone --depth=1 https://github.com/langfuse/langfuse.git`, `cd langfuse`, `docker compose up`. Self-hosted instances send usage stats to PostHog by default, `TELEMETRY_ENABLED=false` turns it off. Lists a Claude Agent SDK integration. A nice trace viewer, but the JSONL log already holds everything the challenge asks for, and Docker on the JupyterHub is uncertain.
- RouteLLM install: `pip install "routellm[serve,eval]"`. Routes chat queries between one strong and one weak model by a cost threshold. Claims up to 85% cost cut at ~95% of GPT-4 quality on MT Bench. It does not route by task type (literature vs code vs vision), which is what B3 needs.
- Conclusion: for B3 the "router" should be a small explicit rule table plus a one-line rationale per call, written by the main agent and logged. That is easier to explain to judges than a learned router.

## 4. Literature tools the agent can call

- arxiv-mcp-server: https://github.com/blazickjp/arxiv-mcp-server, 3.3k stars, Apache-2.0, version 0.8.2 (date not shown). Add to Claude Code: `claude mcp add --transport stdio --scope user arxiv -- uvx arxiv-mcp-server`. Codex: `codex mcp add arxiv -- uvx arxiv-mcp-server`. 19 tools incl. `search_papers`, `get_abstract`, `read_paper_section`, `citation_graph` (Semantic Scholar). No key needed. Optional free `SEMANTIC_SCHOLAR_API_KEY`. README warns the npm package with the same name is unrelated. Verdict: adopt. Note `--scope user` changes user config, so prefer project scope or `--mcp-config` per run.
- PaperQA2: https://github.com/Future-House/paper-qa, 9.8k stars, Apache-2.0. `pip install paper-qa>=5`. Needs local PDFs, does not search. Default OpenAI LLM and embeddings (API key), local option `paper-qa[local]`. Verdict: skip for 2 days.
- PyAlex (OpenAlex): https://github.com/J535D165/pyalex, 437 stars, MIT, `pip install pyalex`. Since 13 Feb 2026 OpenAlex needs a free API key (100 credits/day without, 100,000 with). Verdict: optional backup.
- Semantic Scholar MCP servers (s2-mcp-server on PyPI) and arXiv+OpenAlex MCPs exist per search snippets. Not opened.

## 5. Evidence the team can cite

Agents vs humans:
- RE-Bench (METR, ICML 2025, https://metr.org/blog/2024-11-22-evaluating-r-d-capabilities-of-llms/): at a 2 h budget agents (Claude 3.5 Sonnet, o1-preview) scored higher than human experts on average. At 32 h the average human score was almost twice the best agent. Agents cost several times less per hour. Message: agents win on short budgets, humans on long ones. That fits a 2-day B1 vs B2 comparison.
- AIDE^2, "Recursive self-improvement of AI research agents" (arXiv 2609.26457, 22 Sep 2026): discovered agents matched or exceeded a strong human-engineered research agent on four held-out benchmarks, and reward hacking fell from 55% to 32%. Reward hacking is a real risk to log.
- Beel et al., evaluation of Sakana's AI Scientist (arXiv 2502.14297, SIGIR Forum 2025): 42% of experiments failed from coding errors. Supports the challenge's rule to keep failed experiments.
- autoresearch claims (secondary sources, not Karpathy's own text): 126 experiments overnight, val_bpb 0.9979 to 0.9697 (VentureBeat). Treat as anecdote.

Routing vs single model:
- "Rethinking the Value of Multi-Agent Workflow: A Strong Single Agent Baseline" (arXiv 2601.12307, 18 Jan 2026): one agent matches homogeneous multi-agent workflows. Notes single-LLM cannot capture heterogeneous workflows.
- "The Illusion of Multi-Agent Advantage" (arXiv 2606.13003, Jun 2026): automated multi-agent systems underperform CoT with self-consistency while costing up to 10x more. Expert-designed ones do better.
- For heterogeneous routing gains: OrchMAS (arXiv 2603.03005, Mar 2026) assigns different LLMs to expert roles for scientific reasoning and reports gains. Heterogeneous Swarms (arXiv 2502.04510) reports +18.5% average over 15 baselines. Both from abstracts/snippets only, tables not checked.
- RouteLLM (cost-quality routing between strong and weak model).
- Honest framing for the pitch: the literature is mixed. A B3 win is plausible on cost and on task fit (vision analysis), not guaranteed on accuracy. Report both.

## Unverified
- OpenHands stars, licence, CLI flags (third-party only).
- OpenRouter, Portkey, Helicone details (not opened).
- Claude Code top-level `--model` flag and Codex `-m` flag (not on the pages read).
- Gemini CLI `stats` sub-field names.
- Install command for the Claude Agent SDK.
- Last-commit dates for all GitHub repos (not shown to the fetch tool).
- autoresearch licence file (page shows MIT, one source disagreed).
- All self-reported costs of Deep Researcher Agent.
- AutoResearchClaw, autoscientist, Semantic Scholar and OpenAlex MCP servers.
- Gains in OrchMAS and Heterogeneous Swarms (abstract level only).

## Recommendation

Keep the simple loop. Do not adopt a framework. Borrow these parts:
1. From autoresearch: `program.md` as the agent brief, one editable config/train file, a fixed wall-clock budget per run, keep-or-revert on one metric (val Dice).
2. From Deep Researcher Agent: a `PROJECT_BRIEF.md` that names the existing training script, and an `experiments.jsonl` ledger. Extend each row with `reference`, `hypothesis`, `change`, `result`, `kept`, `failed_reason`.
3. LLM calls through a single `call_llm(role, model, prompt)` wrapper that shells out to `claude -p --output-format json` (no `--bare`), `codex exec --json`, or `gemini -p --output-format json`, and appends one row to `llm_calls.jsonl`: model, role, rationale, input/output/cached tokens, `duration_ms` (or wall clock), retries (count of `api_retry` events or wrapper retries), `total_cost_usd` or token-priced estimate, flagged "estimate".
4. B3 router: a fixed rule table (literature to model A, code to model B, image analysis to model C) where the main agent writes a one-line rationale before each call. B2 is the same code with the table pinned to one model.
5. Literature: arxiv-mcp-server, no key.
6. From CORAL and AIDE^2: keep the validation split and scorer outside what the agent can edit, to stop metric gaming.

## Sources (all accessed 15 Dec 2026)
- https://github.com/karpathy/autoresearch
- https://venturebeat.com/technology/andrej-karpathys-new-open-source-autoresearch-lets-you-run-hundreds-of-ai
- https://github.com/Xiangyue-Zhang/auto-deep-researcher-24x7 , https://arxiv.org/html/2604.05854
- https://github.com/Human-Agent-Society/CORAL
- https://github.com/WecoAI/aideml , https://raw.githubusercontent.com/WecoAI/aideml/main/README.md , https://arxiv.org/abs/2502.13138
- https://github.com/SakanaAI/AI-Scientist-v2 , https://raw.githubusercontent.com/SakanaAI/AI-Scientist-v2/main/README.md
- https://github.com/SamuelSchmidgall/AgentLaboratory , https://agentlaboratory.github.io
- https://code.claude.com/docs/en/headless.md
- https://code.claude.com/docs/en/agent-sdk/cost-tracking.md
- https://code.claude.com/docs/en/agent-sdk/overview.md
- https://code.claude.com/docs/en/sub-agents.md
- https://learn.chatgpt.com/codex/non-interactive-mode
- https://geminicli.com/docs/cli/headless.md
- https://github.com/BerriAI/litellm
- https://simonwillison.net/2026/Mar/24/malicious-litellm/ , https://www.openwall.com/lists/oss-security/2026/03/24/6 , https://www.stepsecurity.io/blog/litellm-1-107-0-compromised-pypi-backdoored-wheels-credential-stealer
- https://github.com/langfuse/langfuse
- https://github.com/lm-sys/RouteLLM
- https://github.com/blazickjp/arxiv-mcp-server
- https://github.com/Future-House/paper-qa
- https://github.com/J535D165/pyalex
- https://metr.org/blog/2024-11-22-evaluating-r-d-capabilities-of-llms/
- https://arxiv.org/abs/2609.26457
- https://arxiv.org/abs/2502.14297
- https://arxiv.org/abs/2601.12307
- https://arxiv.org/abs/2606.13003
- https://arxiv.org/abs/2603.03005 , https://arxiv.org/pdf/2502.04510v2 (snippets only)
