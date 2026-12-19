# LLM agents that tune a steel segmentation model

Microscopy Hackathon 3 (Dec 2026), challenge 1.21, *Agent-Guided Model Design and Optimization for Phase Segmentation in Multiphase Steels*. Group 6, TU Wien: Daniel Petriceanu, David-Alexandru Donosa, Nichita Sorin Sacolic, Andrei Sticlaru.

A U-Net marks ferrite and martensite in SEM images of DP800 steel and reports the martensite area fraction, which sets the strength of the steel. LLM agents then try to improve the training: they read papers, propose a change, train for 8 minutes, look at the score and plan the next try. We compare three tracks:

- **B0:** our fixed baseline, no agent
- **B2:** one LLM (Claude Opus 5.5) in every role
- **B3:** a different LLM per role (Opus, Sonnet, Haiku)

## Result

Martensite IoU on the 20 validation images, Colab A100, agent harness v3.0.0:

| | B0 (3 seeds) | B2 | B3 run 1 | B3 run 2 |
|---|---|---|---|---|
| martensite IoU | 0.8080 ± 0.0043 | 0.8157 | 0.8135 | 0.8165 |
| martensite fraction error (pp) | 1.43 | 1.26 | 1.28 | 1.24 |
| LLM cost | – | $2.94 | $2.43 | $2.73 |

**The agents probably improved the model, but only a little, and it is not proven.** Each agent score is a single training run on seed 0, and the gains are about as large as the spread between seeds. We trained the configuration of B3 run 2 again on two seeds the agent never saw. It beat B0 on both, by +0.0013 and +0.0134. The martensite fraction error did not get better there. The 7 test images were never scored, and we didn't test whether random picks from the menu would do as well. All numbers and their limits: [results/final](results/final/README.md).

## How the agent works

![The agent loop](figures/agent_loop.png)

Every step, what each agent sees, and what the agents really did: **[docs/agent-loop.md](docs/agent-loop.md)**.

## Run it

### 1. Install and get the data

Python 3.10 or newer. Install PyTorch first, then the rest:

```bash
git clone https://github.com/andreisticlaru/microscopy-hackathon-3 && cd microscopy-hackathon-3
pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cpu   # on a GPU machine: /whl/cu126
pip install -r requirements.txt

python scripts/standin_data/fetch_data.py --out data/raw                     # 131 MB from Zenodo
python scripts/standin_data/prepare_data.py --src data/raw/extracted/Data --out data/raw/benchmark
python scripts/standin_data/to_plan_format.py --bench data/raw/benchmark --out ~/mh3data
```

On the TU Wien JupyterHub, `bash scripts/setup_hub.sh` does all of this.

### 2. Set the paths and keys

```bash
export MH3_DATA=~/mh3data MH3_SPLIT=$PWD/data/splits/split_v2.json
export MH3_RESULTS=~/mh3-results        # outside the repo
export MH3_ENV_FILE=~/.mh3.env          # outside the repo
```

`~/.mh3.env` holds one `KEY=value` per line: `ANTHROPIC_API_KEY`, `OPENALEX_API_KEY` and `SPRINGER_OPENACCESS_KEY`. Never commit it.

### 3. Run the agent (harness v3)

One run is 4 tries. It takes about 45 minutes and costs about $2.50 to $3 in LLM calls. The agent compares itself with a B0 made **on the same type of GPU** and refuses to start on another one.

**On a machine with the GPU,** for example a V100:

```bash
python scripts/run_agent.py --track B2 --b0-summary results/split_v2/b0_summary.json
```

**Agent on your laptop, training on a Colab A100** (how our v3 runs were made):

1. Open `notebooks/mh3_colab.ipynb` in Colab on an A100, run the setup cells, the worker cell and the live view cell, and save the notebook. Its saved output holds a secret token, so first read [notebooks/README.md](notebooks/README.md).
2. On the laptop:

```bash
python scripts/colab.py check        # is the worker up?
python scripts/colab.py run scripts/run_agent.py --track B3 --remote --b0-summary results/colab_a100/b0_summary.json
```

`--track` is `B2` or `B3`. Use a new `MH3_RESULTS` folder for each new run. The same command with the same folder continues after a crash. Then check the logbook with `python scripts/check_track.py --track B3 --results-dir $MH3_RESULTS`.

For another GPU, make its B0 first. That and all other options: [docs/harness-v3.md](docs/harness-v3.md).

### 4. Watch it (observability)

In a second terminal, at any time during or after a run:

```bash
python scripts/watch_agent.py --results-dir $MH3_RESULTS                 # then open http://127.0.0.1:8765
```

The page shows every agent's reasoning summary, tool calls, hypothesis cards, the critic's answers, the training curve and the cost. It only reads the trace file. **To try it without a key or a GPU, replay one of our runs:**

```bash
python scripts/watch_agent.py --results-dir results/colab_a100_b3_run2
```

The B0 values at the top of the page (0.803 ± 0.002) are fixed text and belong to the V100. For the older runs of 17 Dec, open `harness/index.html` in a browser.

### 5. Other things to run

```bash
python scripts/run_experiment.py --track B0 --seed 0                       # one baseline training, about 10 min on a GPU
python scripts/predict.py --model <model_dir> --out predictions/ a.png     # phase map and martensite fraction of your image
python scripts/final_results.py                                            # rebuild the tables in results/final/
pytest -q                                                                  # tests, CPU only
```

[`notebooks/demo.ipynb`](notebooks/demo.ipynb) downloads the trained baseline and segments three sample images, on Colab or a laptop.

## What is where

| Folder | What |
|---|---|
| [`src/mh3/`](src/mh3/) | the code: model training, scoring, the agent (`agent/`), the literature tool (`literature/`) |
| [`scripts/`](scripts/) | everything you start from the command line |
| [`results/`](results/README.md) | all scores, logbooks and agent traces; start with `final/` |
| [`docs/`](docs/) | [agent loop](docs/agent-loop.md), [harness reference](docs/harness-v3.md), [project report](docs/project-report.md), [2-page summary](docs/summary/README.md), analysis of the first runs |
| [`harness/`](harness/README.md) | [every harness version](harness/older-versions/README.md) from v0.1 to v3.0.0, and a dashboard of the 17 Dec runs |
| [`data/`](data/) | the train/validation/test split and three sample images |
| [`notebooks/`](notebooks/README.md) | the demo and the Colab worker |
| [`figures/`](figures/), [`tests/`](tests/), [`topic/`](topic/README.md) | figures, tests, the challenge text and the dataset paper |
| [`.claude/`](.claude/README.md) | instructions for Claude Code, our plans and working notes |

## Data and license

Code: [MIT](LICENSE). Data: DP800 images and labels from [Zenodo 11224127](https://zenodo.org/records/11224127) (Medghalchi et al. 2024, CC BY 4.0). The official 170-pair subset was not public, so the split is [our reconstruction](scripts/standin_data/README.md).
