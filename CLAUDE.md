# CLAUDE.md

Team project for **Microscopy Hackathon 3** (ML for microscopy), Dec 15–17, 2026. Team of 4, Group 6. The challenge is chosen from the Miro board; record it under "Our project" below once we decide.

## Hard constraints

- **Deadline: Thu Dec 17, 11:59 PM EST** (= **Fri Dec 18, 05:59 Vienna**). Every task should move us toward a working demo before then. Prefer the simplest approach that works over the ideal one.
- **Everything must be fully open.** The repo will be public, so never commit API keys, `.env` files, tokens or private data. Read keys from environment variables or Colab Secrets.
- **The final demo must be reproducible on free compute** (Colab, Kaggle or a laptop). The organizers provide no GPU. Our team has a V100 (see "Compute" below), so use it to train and sweep, but ship small models or saved weights, plus a notebook that runs on Colab.
- **What we submit:** a ~2-min video, a 1–2 page summary (Google Doc), and this GitHub repo. See [docs/submission-and-judging.md](docs/submission-and-judging.md).

## Our deadlines (TU Wien site, course 165.173, Vienna time)

| When | What |
|---|---|
| Wed Dec 16, 23:59 | Team leader books a presentation slot in TUWEL |
| **Thu Dec 17, 12:00** | **Internal target: working result, code frozen** |
| Thu Dec 17, 15:00–18:00 | 2–3 min local presentation at TU Wien |
| Thu Dec 17, evening | **Our target for the international submission** |
| Fri Dec 18, 05:59 | Hard deadline: 2-min video, 2-page summary, GitHub link |

## Compute

- **Laptops:** no NVIDIA GPU (Daniel's laptop has only Intel UHD 620). CPU only.
- **V100:** TU Wien JaaS DataLAB JupyterHub, https://hub.jaas.datalab.tuwien.ac.at (log in with your TU account). One Tesla V100-SXM2-32GB, driver 580.126.20, CUDA 13.0, 32 GB RAM. Open a terminal there and check `nvidia-smi` first; install PyTorch wheels built for CUDA 12.x or newer. Clone this repo into your home folder there, not into a course's `lectures/` folder. Get code onto it with `git clone`/`git pull` of this repo, not by uploading files by hand. Use it for training and sweeps, then commit only small results or weights. Keep notebooks free of hub-specific absolute paths, so they also run on Colab.
- Never hardcode a hostname, username or absolute path from that machine in committed code. Use CLI arguments or environment variables.

## Team tooling (outside this repo)

- **Team Pulse** (live git and AI dashboard) runs from a separate `team-pulse/` checkout beside this repo, never inside it. Its key (`PULSE_KEY`) lives only in environment variables: never write it into any file in this repo.
- Team Pulse streams every teammate's *uncommitted* diffs to the hub. Don't keep secrets in tracked files, even before committing.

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
- Branches: `main` is the final version and is updated only at the end. `dev` is the shared working branch. Branch every feature or fix off `dev` (named `<name>/<topic>`, e.g. `andrei/baseline-unet`, `daniel/fix-mask-loading`) and merge it back into `dev` when it works. Never commit straight to `main`.
- Don't reformat or restructure files you aren't changing.
- Record decisions (chosen challenge, approach, who owns what) in "Our project" below so every session has the same context.

## Repo layout (planned; create these folders when the challenge is chosen)

```
src/          reusable Python modules (data loading, model, metrics)
notebooks/    exploration + the demo notebook (runs top to bottom on Colab)
scripts/      CLI entry points: train.py, evaluate.py, make_figures.py
figures/      figures for the video and summary, generated by scripts/
data/         small samples only; big datasets are downloaded by a script, never committed
docs/, tools/ hackathon reference (already here)
```

## How to run (fill in when code exists)

```bash
conda create -n mh3 python=3.11 -y && conda activate mh3
pip install -r requirements.txt
python scripts/download_data.py     # fetch the challenge dataset into data/
python scripts/train.py             # on the V100
python scripts/evaluate.py          # metrics + robustness tests
python scripts/make_figures.py      # writes figures/
```

## Our project

- **Team:** David, Andrei, Nick, Daniel
- **Challenge:** 1.21, Agent-Guided Model Design and Optimization for Phase Segmentation in Multiphase Steels (Heeju Ahn, SKKU). Chosen Dec 15. Data: DP800 benchmark of 170 SEM image and mask pairs (143 train, 20 validation, 7 internal test), labels ferrite, martensite and ignore. Deliver phase maps and phase-area fractions, and compare a common baseline (B0) with researcher-led (B1), single-LLM agent (B2) and task-dependent LLM selection (B3) on accuracy, phase-fraction error, researcher effort, run time and LLM resource use. Full text is in `Microscopy Hackathon 3.csv`, the short entry in [docs/challenges.md](docs/challenges.md).
- **Challenge repo / dataset:** everything sorted by source in [topic/](topic/README.md) (proposal, Zenodo record, paper, contact). The prepared 170-pair subset is not public yet.
- **Approach:** _TBD_
- **Roles:** _TBD_
- **Git:** work on branches (`<name>/<topic>`) off `dev`, merge them into `dev` through pull requests. `main` is merged from `dev` only at the end. Nobody force-pushes `main` or `dev`.
