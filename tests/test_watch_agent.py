"""scripts/watch_agent.py reads back what the Tracer writes."""

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from mh3.agent.trace import Tracer  # noqa: E402
from watch_agent import read_new  # noqa: E402


def test_reads_back_tracer_lines_and_waits_for_half_a_line(tmp_path):
    path = tmp_path / "B2-x.txt"
    tracer = Tracer(str(path))
    tracer.emit("track_start", track="B2", tries=4, done=0)
    tracer.emit("token", role="main", text='a "quote"\nand ü')
    with open(path, "ab") as fh:
        fh.write(b"12:00:00 try_end ")
    events, pos = read_new(path, 0, 0)
    assert [e["kind"] for e in events] == ["track_start", "token"]
    assert events[0]["tries"] == 4 and events[1]["role"] == "main" and events[1]["text"] == 'a "quote"\nand ü'
    with open(path, "ab") as fh:
        fh.write(b'{"attempt": 1}\n')
    events, _ = read_new(path, pos, 0)
    assert [(e["kind"], e["attempt"]) for e in events] == [("try_end", 1)]


def test_every_line_of_a_recorded_run_parses():
    trace, = (REPO / "results" / "colab_a100_b3_run2" / "agent_traces").glob("*.txt")
    events, pos = read_new(trace, 0, 0)
    assert pos == trace.stat().st_size and sum(e["kind"] == "try_end" for e in events) == 4
