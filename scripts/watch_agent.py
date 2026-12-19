"""Watch an agent run live in the browser, or replay a finished one. Read-only: no key, no GPU, no cost.

    python scripts/watch_agent.py --results-dir <the run's results folder>      # http://127.0.0.1:8765
    python scripts/watch_agent.py --results-dir results/colab_a100_b3_run2      # replay a recorded run

It follows the newest file in <results-dir>/agent_traces/, which scripts/run_agent.py writes while it runs,
and switches to the next file when another track starts. The page is the one of scripts/agent_gui.py; its
Start button is refused here, because a run is already shown.
"""

import argparse
import glob
import json
import os
import queue
import re
import sys
import threading
import time
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent_gui  # noqa: E402

LINE = re.compile(r"^(\d\d):(\d\d):(\d\d) (\S+)\s+(.*)$")


class FileTracer:
    """What the page needs from mh3.agent.trace.Tracer (listen and txt_path), fed from a trace file."""

    def __init__(self):
        self.history, self.listeners, self.txt_path = [], [], ""
        self._lock = threading.Lock()

    def listen(self):
        q = queue.Queue()
        with self._lock:
            for ev in self.history:
                q.put(ev)
            self.listeners.append(q)
        return q

    def push(self, ev):
        with self._lock:
            self.history.append(ev)
            for q in self.listeners:
                q.put(ev)

    def switch(self, path):
        with self._lock:
            self.txt_path = path
            self.history.clear()
        name = os.path.basename(path)
        self.push({"t": time.time(), "kind": "run_config", "track": name[:2], "trace": name})


def parse(line, midnight):
    """One trace line as an event, or None. The inverse of mh3.agent.trace._line."""
    m = LINE.match(line)
    if not m:
        return None
    h, mi, s, kind, rest = m.groups()
    ev = {"t": midnight + int(h) * 3600 + int(mi) * 60 + int(s), "kind": kind}
    try:
        if kind in ("token", "reasoning", "tool_args"):
            role, text = re.match(r"\[(.*?)\] (.*)$", rest).groups()
            ev.update(role=role, text=json.loads(text))
        else:
            ev.update(json.loads(rest))
    except (ValueError, AttributeError, TypeError):
        ev.update(text=rest)  # a line we can't split is shown as plain text, not dropped
    return ev


def read_new(path, pos, midnight):
    """(events, new position) of the complete lines after byte pos. A half-written last line waits."""
    events = []
    with open(path, "rb") as fh:
        fh.seek(pos)
        for raw in fh:
            if not raw.endswith(b"\n"):
                break
            pos += len(raw)
            if ev := parse(raw.decode("utf-8", "replace").rstrip("\r\n"), midnight):
                events.append(ev)
    return events, pos


def follow(tracer, traces):
    path, pos = None, 0
    while True:
        try:
            files = glob.glob(os.path.join(traces, "*.txt"))
            newest = max(files, key=os.path.getmtime) if files else None
            if newest and newest != path:
                path, pos = newest, 0
                tracer.switch(path)
            if path:
                # shortcut: every line gets the date of the file, so times jump back in a run over midnight
                midnight = time.mktime(time.localtime(os.path.getmtime(path))[:3] + (0, 0, 0, 0, 0, -1))
                events, pos = read_new(path, pos, midnight)
                for ev in events:
                    tracer.push(ev)
        except OSError:
            pass  # locked or moved for a moment: look again next round
        time.sleep(0.5)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results-dir", default=os.environ.get("MH3_RESULTS"), help="default: $MH3_RESULTS")
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    if not a.results_dir:
        ap.error("give --results-dir or set MH3_RESULTS")
    traces = os.path.join(a.results_dir, "agent_traces")
    tracer = FileTracer()
    thread = threading.Thread(target=follow, args=(tracer, traces), daemon=True)
    thread.start()
    agent_gui.STATE.update(tracer=tracer, thread=thread)
    print(f"watching {traces} on http://127.0.0.1:{a.port}")
    ThreadingHTTPServer(("127.0.0.1", a.port), agent_gui.make_handler(argparse.Namespace(demo=False))).serve_forever()


if __name__ == "__main__":
    main()
