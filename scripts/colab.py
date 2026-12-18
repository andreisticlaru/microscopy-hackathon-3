"""Use the Colab worker from the laptop without copying its link and token by hand.

    python scripts/colab.py check                              # is the worker up, on which GPU?
    python scripts/colab.py run scripts/seed_check.py ...      # run any script of ours against the worker
    python scripts/colab.py weights <results-dir>              # fetch the weights of every run in there

The link and token are read from the SAVED output of the worker cell in notebooks/mh3_colab.ipynb (they change
each time that cell runs, so save the notebook after it). MH3_REMOTE_GPU and MH3_REMOTE_TOKEN win when set.
Neither is ever printed or written to a file.
"""

import json
import os
import re
import subprocess
import sys
import urllib.error

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))

from mh3.remote import fetch_weights, remote_health  # noqa: E402

NOTEBOOK = os.path.join(REPO, "notebooks", "mh3_colab.ipynb")
HELP = "In Colab: run the worker cell, then save the notebook (Ctrl+S)."


def link(notebook=NOTEBOOK):
    """(url, token) from the saved worker cell, or None."""
    for cell in json.load(open(notebook, encoding="utf-8"))["cells"]:
        text = "".join("".join(o.get("text", [])) for o in cell.get("outputs", []))
        url = re.findall(r"^MH3_REMOTE_GPU=(https://[a-z0-9-]+\.trycloudflare\.com)\s*$", text, re.M)
        token = re.findall(r"^MH3_REMOTE_TOKEN=([\w-]+)\s*$", text, re.M)
        if url and token:
            return url[-1], token[-1]
    return None


def connect():
    if not (os.environ.get("MH3_REMOTE_GPU") and os.environ.get("MH3_REMOTE_TOKEN")):
        found = link()
        if not found:
            sys.exit("No worker link in the saved notebook. " + HELP)
        os.environ["MH3_REMOTE_GPU"], os.environ["MH3_REMOTE_TOKEN"] = found
    try:
        h = remote_health()
    except urllib.error.HTTPError as e:
        sys.exit(("The saved token is out of date. " if e.code == 401 else f"The worker is gone (HTTP {e.code}). ") + HELP)
    except OSError:
        sys.exit("The worker does not answer. " + HELP)
    print(f"worker: {h['gpu']}, {'training now' if h['busy'] else 'free'}", flush=True)


def weights(results_dir):
    runs, failed = os.path.join(results_dir, "runs"), 0
    for rid in sorted(os.listdir(runs)):
        if os.path.exists(os.path.join(runs, rid, "weights.pt")):
            print(rid, "already here")
            continue
        try:
            print(rid, f"{fetch_weights(rid, os.path.join(runs, rid)) / 1e6:.0f} MB")
        except (urllib.error.URLError, OSError) as e:
            failed += 1
            print(rid, "FAILED:", e)
    return failed


def main():
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd not in ("check", "run", "weights") or (cmd != "check" and not args):
        sys.exit(__doc__)
    connect()
    if cmd == "run":
        env = {**os.environ, "PYTHONPATH": "src"}
        sys.exit(subprocess.run([sys.executable, *args], cwd=REPO, env=env).returncode)
    if cmd == "weights":
        sys.exit(1 if weights(args[0]) else 0)


if __name__ == "__main__":
    main()
