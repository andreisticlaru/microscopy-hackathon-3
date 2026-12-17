# Tool scout 1.21, part 1: Claude Code layer for ML research

Date of research: 15 Dec 2026. All star counts and file facts were read on that date from the GitHub page named in the source list, unless marked otherwise. "Last update" is "not shown" wherever GitHub's page as fetched gave no commit date.

Task context: SEM phase segmentation (ferrite vs martensite) of dual-phase steel, 170 image/mask pairs, PyTorch U-Net, one V100 on a university JupyterHub reached by git pull. Human vs LLM research agents. Must log LLM calls, tokens and time. 2 days left. Windows laptops. Usage-limited Claude plan, so context tokens matter.

Token rule used: about 1k tokens per 5 KB of SKILL.md. About 5k to 6k tokens per MCP server, more for servers with many tools.

## Ranked picks

| # | Name | What it does | Verdict |
|---|---|---|---|
| 1 | ccusage | Reads Claude Code's local session JSONL, reports tokens per session/day as JSON | install |
| 2 | arxiv-mcp-server (plugin with skill) | Search, read by section, cite arXiv papers, citation graph via Semantic Scholar | try |
| 3 | huggingface-trackio skill (huggingface/skills) | Free, local experiment tracking with a dashboard and alerts for agent loops | try |
| 4 | scientific-visualization skill (K-Dense) | Publication figures with colourblind-safe palettes and export checks | try (single skill only) |
| 5 | autoresearch skill (Orchestra AI-Research-SKILLs) | Two-loop autonomous research manager (hypothesis, experiment, log, reflect) | try as a pattern to read, do not run unattended |
| 6 | paper-search-mcp (CLI skill mode) | One CLI over arXiv, Semantic Scholar, OpenAlex, Crossref and 20 more sources | try only if Valency falls short |
| 7 | jupyter-mcp-server (Datalayer) | Lets Claude edit and run cells in a live Jupyter kernel | try only if git pull loop is too slow |
| 8 | pytorch-lightning skill (K-Dense) | Lightning module, trainer, loggers (CSV, W&B, MLflow) | skip for this deadline unless the team already uses Lightning |

Skip list: W&B MCP server, Optuna MCP, drivelineresearch autoresearch-claude-code, Hugging Face vision-trainer skill, whole K-Dense or Orchestra bundles installed at once, MLflow MCP. Reasons in the detail below.

## Overlap with what is already installed

- Valency MCP already covers paper search. arxiv-mcp-server and paper-search-mcp add full-text reading by section and BibTeX export, but overlap on search. Pick at most one.
- The custom publication-harvest skill overlaps paper-search-mcp (bulk pull and open-access PDFs).
- The data plugin (create-viz, data-visualization) overlaps the K-Dense scientific-visualization skill. K-Dense adds journal profiles, palette audit and export checks. The data plugin is enough for a hackathon poster.
- engineering:debug and code-review cover general code work. No ML-specific overlap.
- No installed tool covers token logging of Claude Code sessions (ccusage) or experiment tracking (trackio).

## Details per candidate

### 1. ccusage
- Repo: https://github.com/ryoppippi/ccusage
- What: CLI that reads the JSONL logs Claude Code writes to `~/.claude/projects/` and reports tokens and cost per session, day, month or 5-hour block.
- Install (README): `npx ccusage@latest` (also `bunx ccusage`, `pnpm dlx ccusage`). Session view: `ccusage session`. JSON: add `--json`.
- Stars: 19.9k (GitHub, 15 Dec 2026). Last update: not shown.
- Evidence: none needed. It is a reader of local logs. Useful as an independent check of tokens and time for the Claude Code side of the "LLM agent" runs.
- Token cost: zero context cost. It is a terminal tool, not a skill or MCP.
- Windows: README has no Windows section. Running `npx` in a normal terminal needs no `cmd /c` (that wrapper is only for MCP configs). Needs Node.
- Safety: README describes a telemetry ping at most once per UTC day (version, OS, CPU arch, first command name, random install ID) and says nothing from agent logs is sent. Off in CI and with `--offline`. Opt out with `ccusage telemetry disable` or `DO_NOT_TRACK=1`. Normal runs may fetch LiteLLM pricing data.
- Licence: MIT.
- Verdict: install. Directly serves the "log tokens and time" requirement for Claude Code agents. Set `DO_NOT_TRACK=1`. Note: for agents that call the API from Python, log usage from the API response instead. ccusage only sees Claude Code sessions.

### 2. arxiv-mcp-server
- Repo: https://github.com/blazickjp/arxiv-mcp-server
- What: MCP server with 19 tools: search, abstracts, citation graph, download and read papers by section, LaTeX source, BibTeX export, topic watches. Plugin also bundles a research skill.
- Install (README): `claude mcp add --transport stdio --scope user arxiv -- uvx arxiv-mcp-server`. Plugin route: `claude plugin marketplace add blazickjp/arxiv-mcp-server` then `claude plugin install arxiv-mcp-server@arxiv-mcp`.
- Stars: about 3.3k. Latest release 0.8.2. Last commit date not shown.
- Evidence: none on results. Author's description only.
- Token cost: 19 tool schemas, likely in the 5k to 6k range or a bit above (not measured). Bundled SKILL.md is about 2 KB, so about 0.4k tokens when loaded.
- Windows: README gives a PowerShell line to find `uvx` (`(Get-Command uvx).Source`) and a PowerShell HTTP example. Claude Desktop bundle is macOS only. Needs uv.
- Safety (SKILL.md read): no scripts or hooks. Tells the agent to keep retrieval bounded, read abstracts before downloads, and treat paper text as untrusted. Network: arXiv API, arXiv source archives, Semantic Scholar for citation graph. Papers stored in `~/.arxiv-mcp-server/papers`. HTTP mode binds to 127.0.0.1.
- Licence: Apache-2.0.
- Verdict: try. Best reader for arXiv full text, which Valency may not give. Skip if Valency already returns usable full text.

### 3. huggingface-trackio skill (from huggingface/skills)
- Repo: https://github.com/huggingface/skills (skill at `skills/huggingface-trackio/SKILL.md`)
- What: teaches the agent to log runs with `trackio.init()`, `trackio.log()`, `trackio.finish()`, read metrics with `trackio list/get --json`, and raise `trackio.alert()` for agent loops.
- Install (README): `/plugin marketplace add huggingface/skills`, then `/plugin install hf-cli@huggingface-skills`, then `hf skills add <skill-name>` (here `huggingface-trackio`). The exact name argument is inferred from the skills list, not verified by a run.
- Stars: 11.5k. Last update not shown.
- Evidence: none. Author's description only.
- Token cost: SKILL.md about 4.5 KB, so about 0.9k tokens. The hf-cli plugin also ships a `.mcp.json` pointing at the Hugging Face MCP server, which would add an MCP schema load (not measured).
- Windows: Python package. No Windows notes in the skill.
- Safety (SKILL.md read): no bundled scripts. Network only if you sync to a Space. Auto-created Spaces are public by default, `private=True` keeps them private. Alerts can go to Slack or Discord webhooks if configured.
- Licence: Apache-2.0 (repo).
- Verdict: try. A free tracker that both the human and the agents can log to on the V100, with JSON read-back for the comparison. If the team already logs to CSV, keep CSV and skip this.

### 4. scientific-visualization skill (K-Dense scientific-agent-skills)
- Repo: https://github.com/K-Dense-AI/scientific-agent-skills (renamed from claude-scientific-skills). Skill at `skills/scientific-visualization/`.
- What: figure workflow for Matplotlib, Seaborn, Plotly with honest encodings, Okabe-Ito and Paul Tol palettes, publisher profiles, export checks.
- Install (repo README, whole bundle): `npx skills add K-Dense-AI/scientific-agent-skills` or `gh skill install K-Dense-AI/scientific-agent-skills --agent claude-code`. A per-skill flag (`--skill scientific-visualization`) is used by other repos with the same `npx skills` tool but is not in this README: not verified.
- Stars: 60.6k (repo). 177 skills. Skill frontmatter says version 1.4, last reviewed 2026-10-01.
- Evidence: K-Dense blog and README report gains for other skills (for example PyOpenMS 100% vs 96% task success over 250 runs). All author-reported. Their own summary of an NVIDIA benchmark says skills help routing and weak models but do not improve scientific accuracy. Nothing specific to this skill.
- Token cost: SKILL.md size not measured (GitHub did not show sizes). Has `assets/`, `references/`, `scripts/` loaded on demand. Installing the full bundle puts 177 skill descriptions in every session, a real always-on cost. Install this one skill only.
- Windows: Python 3.11+ and uv. Plotly static export needs local Chrome or Chromium.
- Safety (SKILL.md read): allowed-tools Read, Write, Edit, Bash, Glob, Grep. Six Python scripts (metadata, palette audit, export plan, style preview, presets, export smoke test), described as making no network calls. `uv` installs pinned packages on first run. Tells the agent to fetch an arXiv record for its own citation when online.
- Licence: MIT (repo and this skill's frontmatter). Repo says individual skills may carry other licences.
- Verdict: try, single skill only. Good for the 1 to 2 page summary figures. The data plugin may already be enough.

### 5. autoresearch skill (Orchestra AI-Research-SKILLs)
- Repo: https://github.com/Orchestra-Research/AI-Research-SKILLs (skill at `0-autoresearch-skill/SKILL.md`)
- What: research project manager. Bootstrap with literature search and hypotheses, inner loop of experiments, outer loop of synthesis, writes `research-state.yaml`, `research-log.md`, `findings.md`, commits protocols to git before runs.
- Install (README): `/plugin marketplace add orchestra-research/AI-research-SKILLs` then `/plugin install <category>@ai-research-skills`, or `npx @orchestra-research/ai-research-skills` (interactive). Single-skill command `npx skills add orchestra-research/ai-research-skills --skill autoresearch --agent claude-code` came from a search result, not the README: not verified.
- Stars: 15.3k. 98 skills in 23 categories. Changelog v1.7.1, June 2026.
- Evidence: two demo papers by agents with author-reported results. No independent check.
- Token cost: SKILL.md about 30 KB, so about 6k tokens each time it loads, plus templates and references.
- Windows: no scripts in SKILL.md. Tells the agent to `pip install semanticscholar arxiv`.
- Safety (SKILL.md read): tells the agent to run fully autonomously, not ask permission, and "never stop". In Claude Code it starts `/loop 20m`. Network: Exa MCP, Semantic Scholar, arXiv, CrossRef, pip. Other skills in the repo (ARA Research Manager, SkillEvolve) scan history or share techniques back: review before installing the bundle. Tessl registry shows a Snyk "Critical" rating for this skill (seen in search results, not opened).
- Licence: MIT.
- Verdict: try as a design to copy, not as a running agent. The state files and "lock protocol before run" idea fit the human vs agent comparison. A 20-minute endless loop would burn the usage limit.

### 6. paper-search-mcp (skill/CLI mode)
- Repo: https://github.com/openags/paper-search-mcp
- What: one CLI and MCP over arXiv, PubMed, Semantic Scholar, Crossref, OpenAlex, CORE, OpenReview and more.
- Install (README, skill mode): `uv tool install paper-search-mcp`, then `mkdir -p ~/.claude/skills/paper-search` and `curl -fsSL https://raw.githubusercontent.com/openags/paper-search-mcp/main/claude-code/SKILL.md -o ~/.claude/skills/paper-search/SKILL.md`.
- Stars: 3.3k. Last update not shown.
- Evidence: none.
- Token cost: skill mode has no MCP schema. SKILL.md about 5 KB, so about 1k tokens.
- Windows: the install lines are bash (`mkdir -p`, `curl`). Use Git Bash. README shows Windows Python paths but does not say it was tested on Windows.
- Safety (SKILL.md read): no allowed-tools field. Runs `paper-search` CLI, downloads PDFs to `./downloads`. Sci-Hub fallback exists but is opt-in (`--use-scihub`). Keep it off. Unpaywall sends your configured email.
- Licence: MIT.
- Verdict: try only if Valency misses OpenAlex or Semantic Scholar results. Overlaps publication-harvest.

### 7. jupyter-mcp-server (Datalayer)
- Repo: https://github.com/datalayer/jupyter-mcp-server
- What: MCP server to open notebooks, edit cells and run code in a live kernel. Also a Claude Code plugin with `/datalayer:notebook`, `/datalayer:run`, `/datalayer:status` (from search snippet).
- Install (README): `/plugin marketplace add datalayer/jupyter-mcp-server` then `/plugin install datalayer`. README gives no `claude mcp add` line, only a JSON config with `uvx jupyter-mcp-server@latest` and `JUPYTER_URL`, `JUPYTER_TOKEN`.
- Stars: 1.3k. Version 2.0.0 mentioned. Last update not shown.
- Evidence: none.
- Token cost: one MCP server with many notebook and cell tools, likely 5k to 6k or more (not measured).
- Windows: no Windows section. Needs uv.
- Safety: plugin manifest could not be opened (404), so whether the plugin points at the hosted `https://mcp.datalayer.run/mcp` (OAuth, Datalayer account) or a local server is not verified. README mentions OpenTelemetry hooks, default data sharing not stated. The kernel would run any code Claude sends on the university GPU.
- JupyterHub: README says it works with JupyterHub. Its quick start needs `jupyter-collaboration` and `jupyter-mcp-tools` installed in the JupyterLab server. Whether students can install those on the university hub without admin rights: not verified.
- Licence: BSD-3-Clause.
- Verdict: try only if the git pull loop is too slow. The current git pull flow is simpler and keeps a clean record for the comparison.

### 8. pytorch-lightning skill (K-Dense)
- Repo: https://github.com/K-Dense-AI/scientific-agent-skills (`skills/pytorch-lightning/`)
- What: LightningModule, DataModule, Trainer, callbacks, loggers (CSV default, TensorBoard, W&B, MLflow, Comet). No segmentation content.
- Install: as K-Dense above. Per-skill install not verified.
- Token cost: SKILL.md about 7 KB, so about 1.4k tokens, plus 7 reference files on demand.
- Safety (SKILL.md read): allowed-tools Read, Write, Edit, Bash. Three Python template scripts. Tells the agent to `uv pip install "lightning==2.6.6"` and optionally wandb and mlflow.
- Licence: Apache-2.0 (skill frontmatter).
- Verdict: skip for this deadline. Porting a working U-Net to Lightning costs hours and adds no score.

## Skip list with reasons

- W&B MCP server (https://github.com/wandb/wandb-mcp-server, 72 stars, MIT). Install: `claude mcp add --transport http wandb https://mcp.withwandb.com/mcp --scope user --header "Authorization: Bearer <your-api-key-here>"`. About 38 named tools, so a heavy schema load. Needs a W&B account and API key. Analytics on by default (disable with `MCP_ANALYTICS_DISABLED`). Docs search goes to docs.coreweave.com by default. Only worth it if the team already logs to W&B.
- Optuna MCP (https://github.com/optuna/optuna-mcp, 95 stars, MIT). README covers Claude Desktop only, no Claude Code command. 24 tools. Python 3.12/3.13. Running Optuna in the training script is cheaper than through MCP.
- drivelineresearch/autoresearch-claude-code (https://github.com/drivelineresearch/autoresearch-claude-code, 353 stars, MIT). README: "use WSL on Windows". Installs four hooks into Claude settings, including a Stop hook that blocks turn end while budget remains. Its own showcased result is flagged by the author as not a valid like-for-like gain.
- Hugging Face vision-trainer skill. Trains on Hugging Face Jobs cloud GPUs, which cost money. The team has a free V100.
- Whole K-Dense (177 skills) or Orchestra (98 skills) bundle. Every skill description loads into every session. Take single skills only.
- MLflow MCP (`mlflow mcp run`, MLflow 3.5.1+). Official docs label it experimental and trace-focused. Not needed for a 2-day run.

## Anthropic official marketplace

`anthropics/claude-plugins-official` (49.9k stars, Apache-2.0). Install format: `/plugin install {plugin-name}@claude-plugins-official`. The visible `external_plugins` folder lists 14 plugins (asana, context7, discord, fakechat, firebase, github, gitlab, imessage, laravel-boost, linear, playwright, serena, telegram, terraform). None is for ML, Jupyter, papers or figures. The `/plugins` folder (Anthropic's own) was not listed in the fetched page. The Claude marketplace does list a "Hugging Face Skills" plugin (claude.com/plugins/huggingface-skills), which is the same huggingface/skills repo.

## Unverified

- Per-skill install flags for K-Dense (`--skill`) and Orchestra (`npx skills add ... --skill autoresearch --agent claude-code`).
- The exact skill name for `hf skills add huggingface-trackio`.
- Datalayer plugin manifest content, hosted vs local, telemetry defaults, and whether it can attach to the university JupyterHub without admin rights.
- Real MCP schema token sizes. Numbers above are the rule of thumb, not measured.
- Last commit dates for most repos. GitHub pages as fetched did not show them.
- Snyk "Critical" rating on the Orchestra autoresearch skill (search result only).
- pokutuna/claude-plugins `jupyter` plugin (remote GPU kernel over SSH via jupyter-mcp-server). 3 stars, no licence or install details visible. Not assessed.
- No independent (non-author) evidence was found that any of these tools improves ML research results.
- awesome-claude-code (60.1k stars) list entries were not readable from the fetched page.

## Sources (all read 15 Dec 2026)

- https://github.com/ryoppippi/ccusage
- https://github.com/blazickjp/arxiv-mcp-server
- https://raw.githubusercontent.com/blazickjp/arxiv-mcp-server/main/skills/arxiv-mcp-server/SKILL.md
- https://github.com/huggingface/skills
- https://raw.githubusercontent.com/huggingface/skills/main/skills/huggingface-trackio/SKILL.md
- https://github.com/K-Dense-AI/claude-scientific-skills (shows as K-Dense-AI/scientific-agent-skills)
- https://github.com/K-Dense-AI/scientific-agent-skills/tree/main
- https://raw.githubusercontent.com/K-Dense-AI/scientific-agent-skills/main/skills/scientific-visualization/SKILL.md
- https://raw.githubusercontent.com/K-Dense-AI/scientific-agent-skills/main/skills/pytorch-lightning/SKILL.md
- https://github.com/Orchestra-Research/AI-Research-SKILLs
- https://raw.githubusercontent.com/Orchestra-Research/AI-Research-SKILLs/main/0-autoresearch-skill/SKILL.md
- https://github.com/openags/paper-search-mcp
- https://raw.githubusercontent.com/openags/paper-search-mcp/main/claude-code/SKILL.md
- https://github.com/datalayer/jupyter-mcp-server
- https://jupyter-mcp-server.datalayer.tech/
- https://github.com/wandb/wandb-mcp-server
- https://github.com/optuna/optuna-mcp
- https://github.com/drivelineresearch/autoresearch-claude-code
- https://github.com/anthropics/claude-plugins-official
- https://github.com/anthropics/claude-plugins-official/tree/main/external_plugins
- https://github.com/pokutuna/claude-plugins
- https://github.com/hesreallyhim/awesome-claude-code
- https://mlflow.org/docs/latest/genai/mcp/ (via search result summary)
- https://claude.com/plugins/huggingface-skills (search result)
- https://tessl.io/registry/skills/github/Orchestra-Research/AI-Research-SKILLs/autoresearch (search result, not opened)
