# Harness registry and dashboard

- **Dashboard:** open `index.html` in a browser (no server needed). It shows the runs of 17 Dec (v1.2) and the configuration of v3.0.0. To watch or replay a v3 run, use `scripts/watch_agent.py`. The dashboard has the agents, each version's configuration, a comparison of the versions, every scored try, a replay of the hub session and the skill graph.
- **Data:** `registry/`. It's complete, and an analysis agent reads it directly: start with `registry/README.md`.
- **All versions:** [`older-versions/`](older-versions/README.md) lists every version from v0.1 to v3.0.0, with its commit, and holds the code of those that never ran on the real data.
- **Rebuild:** `python harness/build.py --hub ../hub-results-17-dec`. It reads git (the code at each run's commit), the hub results folder, and the Colab results on `origin/docs/review-notes-17-dec`. Run `git fetch` first.
- **Backlog:** our own model of the parts of a harness is in [.claude/plans/harness-components.md](../.claude/plans/harness-components.md).
