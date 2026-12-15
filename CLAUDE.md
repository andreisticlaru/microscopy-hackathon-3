# CLAUDE.md

Team project for **Microscopy Hackathon 3** (ML for microscopy), Dec 15–17, 2026. Team of 4, Group 6. The challenge is chosen from the Miro board; record it under "Our project" below once we decide.

## Hard constraints

- **Deadline: Thu Dec 17, 11:59 PM EST.** Every task should move us toward a working demo before then. Prefer the simplest approach that works over the ideal one.
- **Everything must be fully open.** The repo will be public, so never commit API keys, `.env` files, tokens or private data. Read keys from environment variables or Colab Secrets.
- **Must run on free compute** (Colab or Kaggle, or a laptop). No GPU or cloud credits are provided. Keep models small and datasets downsampled.
- **What we submit:** a ~2-min video, a 1–2 page summary (Google Doc), and this GitHub repo. See [docs/submission-and-judging.md](docs/submission-and-judging.md).

## What the judges reward

Domain understanding, physical significance and solution robustness. So:
- Tie every method to the physics of the microscope or sample. Say *why* it makes sense, not just that the metric went up.
- Test robustness: noise levels, different samples or settings, failure cases. Report where the method breaks.
- Prefer results we can explain over black-box results.

## Where things are

- [README.md](README.md): overview and folder map
- [docs/](docs/): schedule, rules, submission, prizes, links
- [tools/digital-twins.md](tools/digital-twins.md): the microscope simulators (DTMicroscope, TEM-view, EDMORE, Virtual SEM)
- [tools/claude-api.md](tools/claude-api.md): Claude API setup and the current API rules
- [tools/valency-mcp.md](tools/valency-mcp.md): literature search through MCP

When you need hackathon facts (dates, rules, links), read these files rather than guessing. If a fact isn't there, say so.

## Code conventions

- Python 3.10+. Notebooks are fine for exploration and the demo. Move reused logic into `.py` modules so notebooks stay short.
- Every notebook must run top to bottom on a fresh Colab runtime: `pip install` cells at the top, no absolute local paths.
- Pin dependencies in `requirements.txt`.
- Fix random seeds so results are reproducible.
- Save the figures used in the video and summary to `figures/`, created by code rather than by hand.
- Use the libraries the simulators already provide (e.g. the DTMicroscope/pycroscopy stack) before adding new ones.

## Claude API rules

Follow [tools/claude-api.md](tools/claude-api.md). In short:
- Default model `claude-opus-5-5`. Use `claude-haiku-5-5` for bulk or iteration runs.
- Don't send `thinking` budgets, `temperature`/`top_p`/`top_k`, assistant prefill, or forced `tool_choice`; all return 400 on current models. Control depth with `output_config={"effort": ...}`.
- Images must be PNG, JPEG, GIF or WebP. Convert TIFF, DM4 and H5 first.
- For agents that drive an instrument, expose the simulator functions as tools (Tool Runner).

## Teamwork

- Four people commit to this repo. Keep changes small and focused, and work on branches so we don't overwrite each other.
- Branches: `main` is the final version and is updated only at the end. `dev` is the shared working branch. Branch every feature or fix off `dev` (e.g. `feature/baseline-unet`, `fix/mask-loading`) and merge it back into `dev` when it works. Never commit straight to `main`.
- Don't reformat or restructure files you aren't changing.
- Record decisions (chosen challenge, approach, who owns what) in "Our project" below so every session has the same context.

## Our project

- **Challenge:** 1.21, Agent-Guided Model Design and Optimization for Phase Segmentation in Multiphase Steels (Heeju Ahn, SKKU). Chosen Dec 15. Data: DP800 benchmark of 170 SEM image and mask pairs (143 train, 20 validation, 7 internal test), labels ferrite, martensite and ignore. Deliver phase maps and phase-area fractions, and compare a common baseline (B0) with researcher-led (B1), single-LLM agent (B2) and task-dependent LLM selection (B3) on accuracy, phase-fraction error, researcher effort, run time and LLM resource use. Full text is in `Microscopy Hackathon 3.csv`, the short entry in [docs/challenges.md](docs/challenges.md).
- **Approach:** _TBD_
- **Roles:** _TBD_
