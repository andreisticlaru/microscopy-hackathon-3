"""Agent loop for tracks B2 and B3: propose a change, run it, score it, log it, repeat.

Run the self-check with fake parts (no GPU, no API key needed):
    python scripts/agent_loop.py
"""
import json
import time
from pathlib import Path

# The three ideas from the dataset paper (Medghalchi et al. 2024). The fake proposer walks this list.
PAPER_IDEAS = [
    {"idea": "add Dice to the cross-entropy loss", "source": "Medghalchi 2024, Fig. 10", "change": {"loss": "ce+dice"}},
    {"idea": "brightness and contrast augmentation", "source": "Medghalchi 2024", "change": {"augment": "brightness"}},
    {"idea": "light morphological closing of the map", "source": "Medghalchi 2024", "change": {"postprocess": "closing"}},
]


def fake_propose(history):
    """Stands in for the LLM: returns the next paper idea, plus fake token use."""
    proposal = PAPER_IDEAS[len(history) % len(PAPER_IDEAS)]
    return proposal, {"model": "fake", "tokens": 0, "cost_usd": 0.0}


def fake_run(config):
    """Stands in for training + scoring: a made-up but repeatable validation score."""
    bonus = {"loss": 0.02, "augment": 0.03, "postprocess": 0.01}
    iou = 0.80 + sum(bonus[k] for k in config if k in bonus)
    return {"iou_martensite": round(iou, 3), "gpu_seconds": 0.0}


def run_loop(track, budget, propose, run, logbook, metric="iou_martensite"):
    """Try `budget` proposals on top of the best config so far. Returns the best log row."""
    best_config, history = {}, []
    best = None
    for attempt in range(1, budget + 1):
        proposal, llm = propose(history)
        config = {**best_config, **proposal["change"]}
        scores = run(config)
        row = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "track": track, "try": attempt,
               "idea": proposal["idea"], "source": proposal["source"], "config": config,
               "scores": scores, "llm": llm}
        history.append(row)
        with open(logbook, "a", encoding="utf-8") as f:  # append, so a crash never loses earlier tries
            f.write(json.dumps(row) + "\n")
        if best is None or scores[metric] > best["scores"][metric]:
            best, best_config = row, config  # keep a change only if the validation score went up
    return best


if __name__ == "__main__":
    log = Path("logbook-selfcheck.jsonl")
    log.unlink(missing_ok=True)
    best = run_loop("B2", budget=3, propose=fake_propose, run=fake_run, logbook=log)
    rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 3 and [r["try"] for r in rows] == [1, 2, 3]
    assert best["scores"]["iou_martensite"] == 0.86 and best["try"] == 3
    assert best["config"] == {"loss": "ce+dice", "augment": "brightness", "postprocess": "closing"}
    log.unlink()
    for r in rows:
        print(r["try"], r["idea"], "->", r["scores"]["iou_martensite"])
    print("self-check passed, best try:", best["try"])
