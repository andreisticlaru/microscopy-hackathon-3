# ML tools for challenge 1.21: what to adopt

Date: 15 Dec 2026. Four Opus 5.5 researchers searched GitHub, the web and community sites. Nothing was installed or run. The detailed findings with all sources are in `tool-scout-1.21/`, files 1 to 4.

## The short answer

There is no ready-made skill or agent framework that does our task. Two researchers reached that from different sides. The gain is in a small library stack, three CLI flags for logging, and a set of rules copied from Karpathy's autoresearch. Our own agent loop stays, and it is about one function.

## Must fix first: PyTorch on the V100

Checked by me against the PyTorch wheel index and the PyTorch notice of 4 Sep 2026.

- A plain `pip install torch` now gives 2.15.0. From 2.15 PyTorch ships no CUDA 12 builds, and that drops Volta cards. The V100 is a Volta card.
- PyTorch 2.14 is the last release that works. The index has `2.14.1+cu126` for Python 3.11.
- So on the hub: `pip install torch==2.14.1 torchvision --index-url https://download.pytorch.org/whl/cu126`
- The repo's `CLAUDE.md` says "CUDA 12.x or newer". The "or newer" part is wrong for this card.
- Not checked: that the hub's driver runs this build (it should, drivers are backward compatible), and the matching torchvision version. Run `python -c "import torch; print(torch.cuda.is_available())"` once on the hub.

## 1. Ranked shortlist

| # | Tool | What it gives us | Install | Token cost | Verdict |
|---|---|---|---|---|---|
| 1 | segmentation_models_pytorch 0.6.0 | U-Net and 11 other architectures, 800+ encoders, Dice, Focal, Tversky and Lovasz losses with ignore index | `pip install segmentation-models-pytorch` | none | Use. This is B0 and the agent's search space. |
| 2 | torchmetrics 1.9.0 | Per-phase IoU with `ignore_index=255` | `pip install torchmetrics` | none | Use |
| 3 | albumentations 2.0.8 | Augmentations applied to image and mask together | `pip install albumentations==2.0.8` | none | Use, pinned. The project was archived on 7 Dec 2026. |
| 4 | `claude -p --output-format json` | Tokens, time, turns and estimated cost per call, on a subscription login | built in | none | Use for B2 and B3 logging. Never `--bare`, it needs an API key. |
| 5 | `codex exec --json`, `gemini -p --output-format json` | The same for Astra and Gemini | built in | none | Use for B3 |
| 6 | Karpathy autoresearch | The loop pattern: one brief, one editable file, fixed time per run, keep or revert on one metric | none, read it | none | Copy the rules. Do not clone. It trains a text model. |
| 7 | ccusage | Token totals per session from Claude Code's local logs | `npx ccusage@latest` (not verified by me) | none | Use as a cross-check. Set `DO_NOT_TRACK=1`. |
| 8 | MicroNet encoder weights (NASA) | Encoders pretrained on microscopy images | weights only, from Hugging Face | none | Try as one A/B against ImageNet. Good first idea for B1. |
| 9 | arxiv-mcp-server 0.8.2 | arXiv search and reading by section for the agent | `claude mcp add --transport stdio --scope user arxiv -- uvx arxiv-mcp-server` | about 5k per session | Try. Overlaps Valency on search. |
| 10 | nnU-Net v2 2.8.1 | The paper's own method | `pip install nnunetv2` | none | Try one reference run if the GPU is free |
| 11 | MONAI 1.6.2 | Ready boundary losses | `pip install monai` | none | Try, losses only |
| 12 | jupytext | Write the Colab notebook as a `.py` file, then convert | `pip install jupytext` (not verified) | none | Use on Thursday |

Versions in rows 1, 2, 3, 9, 10 and 11 were confirmed on PyPI by me on 15 Dec 2026.

Minimal stack for B0: torch 2.14.1 cu126, segmentation_models_pytorch, timm, albumentations 2.0.8, torchmetrics, pyyaml. One JSONL log and one `metrics.json` per run.

## 2. Skip list

| Tool | Reason |
|---|---|
| AI Scientist v2, Agent Laboratory | Built to write papers. Need paid API keys. |
| AIDE | API keys only. Writes its own script. |
| LiteLLM | API keys only. Two malicious PyPI releases in 2026. |
| RouteLLM | Splits strong against weak model only. Does not route by task. |
| Weights and Biases, its MCP | Account, key, analytics on by default, about 38 tools. A JSONL file is easier for the agent to read. |
| Optuna MCP | 24 tools. Call Optuna inside the training script if needed. |
| Hydra, Lightning | Heavy. Plain YAML is easier for an agent to edit. |
| SAM 2, micro-sam, DINOv3 | Too heavy for 143 images, or weights are gated. |
| SegFormer nvidia weights | Licence is research or evaluation only. |
| NASA MicroNet pip package | Pins an old smp version and breaks on 0.6.0. Take the weights only. |
| Whole K-Dense or Orchestra skill bundles | 177 skill descriptions would load in every session. |
| Orchestra autoresearch, run as is | Tells the agent to never stop and starts its own loop. Read it as a design only. |

## 3. Setup order

1. On the hub, install torch 2.14.1 cu126 and confirm the GPU is seen.
2. Install the minimal stack. Pin all versions in `requirements.txt`.
3. Build B0 with segmentation_models_pytorch, a config file in, `metrics.json` out.
4. Run each of the three CLIs once with JSON output and note the real field names.
5. Write `call_llm(role, model, prompt)`. It calls a CLI and appends one row to `llm_calls.jsonl`.
6. Add the rules below to the repo's `CLAUDE.md` through a pull request into `dev`.
7. Optional: arxiv-mcp-server for the literature step.

## 4. Ready-to-paste CLAUDE.md block

```markdown
## Experiment rules (all tracks, humans and agents)

- An agent may edit only `scripts/train.py` and `configs/`. The scoring code, the data and the split files are off limits.
- Nobody loads the test split before the final run. Tune on validation only.
- Every reported number comes from `scripts/evaluate.py` and nowhere else.
- One run is one config file and one seed. Change the config, not the code, where possible.
- Do a 1-epoch smoke test before every full run.
- Start full runs detached, with output to a log file. Read only the tail of the log.
- Save a checkpoint every epoch under the home folder. Runs must be able to resume.
- Append one row per run to `experiments.jsonl`: track, hypothesis, reference, config, seed, validation metrics, minutes, human minutes, and failed_reason if it failed. Never edit or delete old rows.
- Append one row per LLM call to `llm_calls.jsonl`: role, model, why this model, tokens in and out, seconds, retries.
- Rerun anything promising with 2 more seeds and compare medians.
- Treat a surprisingly good score as a bug or a leak first. Never weaken a check to make a run pass.
- Before the final test run, check that the scoring code and split files match their committed hashes.
```

## 5. Licence and cost

- Everything in the shortlist is MIT, Apache-2.0 or BSD-3. All allow a public, open project.
- The Zenodo data is CC BY 4.0, so we must credit it.
- Nothing here costs money. Agent calls run on the team's subscriptions. Cost figures from the CLIs are list-price estimates, so report tokens as the real number.

## 6. Unverified

- Reddit and X refused access. YouTube was not searched. The social media part is thin.
- Every claim that a tool improves results comes from that tool's authors.
- Whether the MicroNet weights load cleanly into an smp 0.6 encoder.
- The exact JSON field names of the three CLIs, and their model flags.
- The ccusage and jupytext install commands (I could not open the ccusage README).
- Single-skill install flags for K-Dense and Orchestra.
- A dataset note says 164 train and 7 test with a third "damage" class. The challenge says 143, 20 and 7 with two phases. Check when the inner archives are opened.
- Evidence to cite, read by the researchers and not by me: RE-Bench (agents ahead at 2 hours, humans almost twice as good at 32 hours), two 2026 papers finding one strong agent often matches multi-agent setups.

## 7. Sources

Full lists with links and dates are at the end of each findings file. The ones I checked myself:

- PyTorch notice, 4 Sep 2026: https://dev-discuss.pytorch.org/t/notice-cuda-12-6-wheels-will-no-longer-be-published-from-pytorch-2-15-drops-maxwell-pascal-volta/3432
- PyTorch wheel index: https://download.pytorch.org/whl/cu126/torch/
- PyPI pages for torch, segmentation-models-pytorch, albumentations, torchmetrics, timm, nnunetv2, monai, arxiv-mcp-server, read 15 Dec 2026
