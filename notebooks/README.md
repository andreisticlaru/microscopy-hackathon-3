# Notebooks

`mh3_colab.ipynb` is committed with its outputs cleared. When it runs in Colab, its saved outputs hold the worker token and the tunnel address, so that copy must never be committed.

Run this once on your own clone so git ignores your local changes to the notebook:

    git update-index --skip-worktree notebooks/mh3_colab.ipynb

To change the committed notebook on purpose, undo it first, clear all outputs, commit, then run the command above again:

    git update-index --no-skip-worktree notebooks/mh3_colab.ipynb

If `git pull` stops on this file ("Your local changes ... would be overwritten"), never commit to get past it. Move your Colab copy out of the repo, run the `--no-skip-worktree` command, then `git checkout -- notebooks/mh3_colab.ipynb`, pull, and set skip-worktree again.

`tests/test_repo_hygiene.py` fails if the committed or staged notebook has outputs, a token value or a `trycloudflare.com` address.

## What runs where (agent on the laptop, training on Colab)

| Where | What |
|---|---|
| Laptop | The agent, the LLM calls, the keep rule and the logbook. It sends one training job at a time. |
| Colab | A small worker started by the notebook's worker cell. For each job it runs our `train.py` from this repo on the GPU and scores the result. It accepts only settings from the menu, never code. |
| Between them | A tunnel with a link and a token, both new each time the worker cell runs. |

So the training code does run on Colab, but the laptop starts it, not a notebook cell. The **live view** cell below the worker cell shows every job: who started it, its settings, its progress and its score.

**Per Colab session, by hand:** run cells 1 to 3, the worker cell and the live view cell, then save the notebook. **Everything else, from the laptop:**

    python scripts/colab.py check                       # is the worker up?
    python scripts/colab.py run scripts/run_agent.py --track B3 --remote ...
    python scripts/colab.py weights <results-dir>       # fetch the weights after a run

`colab.py` reads the link and token from the saved notebook and never prints them. Colab deletes its disk when the session ends, so fetch the weights before disconnecting.
