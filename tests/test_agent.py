"""The T5 agent loop with a scripted fake model: no API key, no GPU, no network."""

import json

import pytest

pytest.importorskip("langchain")

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel  # noqa: E402
from langchain_core.messages import AIMessage  # noqa: E402

from mh3.agent.card import HypothesisCard, verdict  # noqa: E402
from mh3.agent.loop import AgentLoop  # noqa: E402
from mh3.agent.models import Router  # noqa: E402
from mh3.runner import RunResult  # noqa: E402

B0 = {"iou_martensite": {"mean": 0.80, "std": 0.002}, "frac_mae_pp": {"mean": 3.0, "std": 0.2}}


class FakeToolModel(GenericFakeChatModel):
    streaming: bool = False  # set True like ChatAnthropic(streaming=True), so tokens reach the callbacks

    def bind_tools(self, tools, **kw):
        return self

    def _stream(self, messages, stop=None, run_manager=None, **kw):
        """Word-by-word text like a real streaming model; tool calls in one chunk (the base fake drops them)."""
        from langchain_core.messages import AIMessageChunk
        from langchain_core.outputs import ChatGenerationChunk
        msg = next(self.messages)
        words = msg.content.split(" ") if msg.content else []
        for i, w in enumerate(words):
            chunk = ChatGenerationChunk(message=AIMessageChunk(content=w + (" " if i < len(words) - 1 else "")))
            if run_manager:
                run_manager.on_llm_new_token(chunk.text, chunk=chunk)
            yield chunk
        if msg.tool_calls:
            yield ChatGenerationChunk(message=AIMessageChunk(content="", tool_call_chunks=[
                {"name": c["name"], "args": json.dumps(c["args"]), "id": c["id"], "index": 0} for c in msg.tool_calls]))


def call(name, args, i=0):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": f"c{i}", "type": "tool_call"}])


def card(lr="0.001", hyp="If lr goes down, IoU goes up, because steps are smaller."):
    return {"changes": [{"key": "lr", "value": lr}], "hypothesis": hyp, "metric": "iou_martensite",
            "direction": "up", "expected_size": 0.01, "falsified_if": "IoU does not rise",
            "own_reasoning": "smaller steps"}


def script(per_role):
    """model_factory that replays per_role[role] (a list of message lists, one per agent run)."""
    runs = {r: list(v) for r, v in per_role.items()}

    def factory(name, role, meter):
        msgs = runs[role].pop(0)
        return FakeToolModel(messages=iter(msgs + [AIMessage(content="done, card submitted")]), callbacks=[meter], streaming=True,
                             metadata={"mh3_role": role})
    return factory


def fake_runner(iou):
    seen = []

    def run(config, track, seed=0, **kw):
        seen.append(config)
        return RunResult("r1", "ok", {"iou_martensite": iou, "frac_mae_pp": 3.0, "per_image": [
            {"id": "a", "iou_martensite": iou, "frac_pred": 0.3, "frac_gt": 0.25}]}, 480.0, 500.0, None)
    run.seen = seen
    return run


@pytest.fixture
def summary(tmp_path):
    p = tmp_path / "b0.json"
    p.write_text(json.dumps(B0))
    return str(p)


def make(tmp_path, summary, factory, runner, tries=1, **kw):
    return AgentLoop("B3", runner=runner, model_factory=factory, tries=tries, results_dir=str(tmp_path / "res"),
                     summary_path=summary, log=lambda *a: None, **kw)


def make_v2(tmp_path, summary, factory, runner, tries=1, track="B2", **kw):
    from mh3.agent.loop_v2 import AgentLoopV2
    return AgentLoopV2(track, runner=runner, model_factory=factory, tries=tries, results_dir=str(tmp_path / "res"),
                       summary_path=summary, log=lambda *a: None, **kw)


def go():
    return [call("submit_review", {"verdict": "go", "issues": []})]


def analysis():
    return [call("submit_analysis", {"observations": ["IoU 0.82"], "candidate_causes": ["lr"],
                                     "next_question": "seed?"})]


def test_one_try_keeps_and_logs(tmp_path, summary):
    runner = fake_runner(0.82)
    loop = make(tmp_path, summary, script({"main": [[call("submit_card", card())]], "critic": [go()],
                                          "analyst": [analysis()]}), runner)
    best = loop.run_track()
    assert runner.seen[0]["lr"] == pytest.approx(0.001)
    assert best["decision"] == "keep" and best["verdict"]["verdict"] == "confirmed"
    assert best["analysis"]["next_question"] == "seed?"
    assert best["skills_missing"] == [] and "propose" in best["skills_used"]
    assert [c["role"] for c in best["model_choices"]] == ["main", "critic", "analyst"]
    assert best["model_choices"][0]["model"] == "claude-opus-5-5"


def test_rejected_card_is_fixed_in_same_run(tmp_path, summary):
    bad = card(lr="7")  # not on the menu
    loop = make(tmp_path, summary, script({"main": [[call("submit_card", bad, 0), call("submit_card", card(), 1)]],
                                          "critic": [go()], "analyst": [analysis()]}), fake_runner(0.80))
    row = loop.run_track() or loop_rows(tmp_path)[0]
    assert len(row["rejected_cards"]) == 1 and row["status"] == "ok"


def loop_rows(tmp_path):
    from mh3._deps import read_rows
    return read_rows("B3", str(tmp_path / "res"))


def test_no_card_counts_as_failed_try_and_resume(tmp_path, summary):
    runner = fake_runner(0.82)
    nothing = [AIMessage(content="I give up")]
    loop = make(tmp_path, summary, script({"main": [nothing]}), runner, tries=1)
    assert loop.run_track() is None
    rows = loop_rows(tmp_path)
    assert rows[0]["status"] == "failed" and runner.seen == []
    # resume: a second loop with tries=1 has nothing left to do
    make(tmp_path, summary, script({}), runner, tries=1).run_track()
    assert len(loop_rows(tmp_path)) == 1


def test_critic_revise_sends_card_back_once(tmp_path, summary):
    revise = [call("submit_review", {"verdict": "revise", "issues": ["no control"]})]
    loop = make(tmp_path, summary, script({"main": [[call("submit_card", card())],
                                                    [call("submit_card", card(lr="0.0001"))]],
                                          "critic": [revise, go()], "analyst": [analysis()]}), fake_runner(0.79))
    loop.run_track()
    row = loop_rows(tmp_path)[0]
    assert [c["verdict"] for c in row["critique"]] == ["revise", "go"]
    assert row["config"]["lr"] == pytest.approx(0.0001) and row["decision"] == "revert"


def test_router_escalates_b3_only():
    r = Router("B3")
    assert r.pick("analyst") == "claude-haiku-5-5"
    r.failed("analyst")
    assert r.pick("analyst") == "claude-sonnet-5-5"
    r.succeeded("analyst")
    assert r.pick("analyst") == "claude-haiku-5-5"
    b2 = Router("B2")
    b2.failed("analyst")
    assert b2.pick("analyst") == "claude-opus-5-5"


def test_verdict_noise_band():
    c = HypothesisCard(**card()).model_dump()
    noise = {"iou_martensite": 0.004}
    assert verdict(c, {"iou_martensite": 0.80}, {"iou_martensite": 0.803}, noise)["verdict"] == "inconclusive"
    assert verdict(c, {"iou_martensite": 0.80}, {"iou_martensite": 0.81}, noise)["verdict"] == "confirmed"
    assert verdict(c, {"iou_martensite": 0.80}, {"iou_martensite": 0.79}, noise)["verdict"] == "refuted"


class FakeLit:
    """Stands in for LiteratureSession: accepts only passage P1, no network."""

    def __init__(self):
        self.tries, self.outcomes = [], []

    def start_try(self, n):
        self.tries.append(n)

    def calls_left(self):
        return 4

    def check_evidence(self, items):
        from mh3.literature import EvidenceResult
        bad = [f"{i['passage']}: not read" for i in items if isinstance(i, dict) and i["passage"] != "P1"]
        cites = [{"passage": i["passage"]} for i in items if isinstance(i, dict) and i["passage"] == "P1"]
        return EvidenceResult(not bad, bad, cites, [])

    def record_outcome(self, t, before, after, citations=None):
        self.outcomes.append(t)
        self.scored = citations
        return []

    def try_summary(self, t):
        return {"try": t}


def test_literature_evidence_checked(tmp_path, summary, monkeypatch):
    import mh3.literature
    monkeypatch.setattr(mh3.literature, "langchain_tools", lambda lit: [])
    ev = lambda p: {**card(), "evidence": [{"passage": p, "quote": "q", "supports": "lr", "expect": "up"}], "own_reasoning": None}
    lit = FakeLit()
    main = [call("ask_researcher", {"question": "lr?"}, 0), call("submit_card", ev("P9"), 1),
            call("submit_card", ev("P1"), 2)]
    loop = make(tmp_path, summary, script({"main": [main], "researcher": [[]], "critic": [go()],
                                          "analyst": [analysis()]}), fake_runner(0.82), lit=lit)
    row = loop.run_track()
    assert row["rejected_cards"] == [["P9: not read"]] and row["sources"] == ["P1"]
    assert lit.tries == [1] and lit.outcomes == [1] and row["literature"] == {"try": 1}
    assert lit.scored == [{"passage": "P1"}]  # only the card that was run, not the rejected P9 card
    assert "researcher" in [c["role"] for c in row["model_choices"]]


def test_check_track_gates(tmp_path, summary):
    import importlib.util
    spec = importlib.util.spec_from_file_location("check_track", "scripts/check_track.py")
    ct = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ct)
    make(tmp_path, summary, script({"main": [[call("submit_card", card())]], "critic": [go()],
                                    "analyst": [analysis()]}), fake_runner(0.82)).run_track()
    rows = loop_rows(tmp_path)
    assert ct.check_rows(rows) == []
    assert rows[0]["llm"]["calls"] == 6 and {c["role"] for c in rows[0]["llm"]["per_call"]} == {"main", "critic", "analyst"}
    rows[0]["verdict"] = None
    assert ct.check_rows(rows) == ["try 1: scored but has no verdict"]


def test_tracer_sees_every_step(tmp_path, summary):
    from mh3.agent.trace import Tracer
    tr = Tracer(str(tmp_path / "trace.txt"))
    q = tr.listen()
    make(tmp_path, summary, script({"main": [[call("submit_card", card())]], "critic": [go()],
                                    "analyst": [analysis()]}), fake_runner(0.82), tracer=tr).run_track()
    kinds = {e["kind"] for e in tr.history}
    assert {"track_start", "try_start", "skill", "agent_start", "llm_start", "token", "tool_start", "tool_end",
            "check", "card", "critique", "train_start", "train_end", "verdict", "analysis", "try_end"} <= kinds
    assert {e["role"] for e in tr.history if e["kind"] in ("token", "tool_start")} == {"main", "critic", "analyst"}
    assert q.qsize() == len(tr.history)
    txt = (tmp_path / "trace.txt").read_text(encoding="utf-8")
    assert "submit_card" in txt and "verdict" in txt


def test_user_role_models_override_b3():
    r = Router("B3", role_models={"analyst": "claude-opus-5-5"})
    assert r.pick("analyst") == "claude-opus-5-5" and r.pick("critic") == "claude-sonnet-5-5"


def test_v2_free_agent_respects_run_budget(tmp_path, summary):
    from mh3.agent.loop_v2 import AgentLoopV2
    runner = fake_runner(0.82)
    main = [call("show_state", {}, 0), call("run_experiment", card(lr="7"), 1),  # off the menu: rejected, free
            call("run_experiment", card(), 2), call("inspect_errors", {"run": 1}, 3),
            call("run_experiment", card(lr="0.0001"), 4), call("run_experiment", card(lr="0.0003"), 5),
            call("finish", {"summary": "budget spent"}, 6)]
    loop = AgentLoopV2("B2", runner=runner, model_factory=script({"main": [main], "critic": [go(), go()]}), tries=2,
                       results_dir=str(tmp_path / "res"), summary_path=summary, log=lambda *a: None)
    loop.run_track()
    from mh3._deps import read_rows
    rows = read_rows("B2", str(tmp_path / "res"))
    assert len(rows) == 2 and len(runner.seen) == 2  # the third run was refused by code
    assert rows[0]["rejected_cards"] and rows[0]["decision"] == "keep" and rows[0]["loop"] == "v2"
    assert rows[1]["config"]["lr"] == pytest.approx(0.0001) and loop.finished == "budget spent"


def test_revise_round_gets_previous_card_and_research(tmp_path, summary, monkeypatch):
    import mh3.literature
    from mh3.agent.trace import Tracer
    monkeypatch.setattr(mh3.literature, "langchain_tools", lambda lit: [])
    seen = []

    class Lit(FakeLit):
        def check_evidence(self, items):
            seen.append(items)
            return super().check_evidence(items)

    ev = {**card(), "own_reasoning": None, "evidence": [
        {"passage": "P1", "quote": "q", "supports": "lr", "expect": "for"},
        {"passage": "P1", "quote": "q", "supports": "crop", "expect": "against the other option"}]}
    revise = [call("submit_review", {"verdict": "revise", "issues": ["stretched"]})]
    main = [[call("ask_researcher", {"question": "lr?"}, 0), call("submit_card", ev, 1)], [call("submit_card", ev, 0)]]
    tracer = Tracer(str(tmp_path / "t.txt"))
    loop = make(tmp_path, summary, script({"main": main, "researcher": [[]], "critic": [revise, go()],
                                          "analyst": [analysis()]}), fake_runner(0.82), lit=Lit(), tracer=tracer)
    loop.run_track()
    prompts = [e["text"] for e in tracer.history if e["kind"] == "prompt" and e["role"] == "main"]
    assert "Your previous card" not in prompts[0]
    assert "Your previous card" in prompts[1] and "Question: lr?" in prompts[1]
    # only the quote about the changed setting carries the card's metric (its outcome gets scored)
    assert "metric" in seen[0][0] and "metric" not in seen[0][1]


def test_rejected_cards_kept_from_every_propose_round(tmp_path, summary):
    revise = [call("submit_review", {"verdict": "revise", "issues": ["no control"]})]
    main = [[call("submit_card", card(lr="7"), 0), call("submit_card", card(), 1)],
            [call("submit_card", card(lr="9"), 0), call("submit_card", card(lr="0.0001"), 1)]]
    loop = make(tmp_path, summary, script({"main": main, "critic": [revise, go()], "analyst": [analysis()]}),
                fake_runner(0.79))
    loop.run_track()
    rejected = loop_rows(tmp_path)[0]["rejected_cards"]
    assert len(rejected) == 2 and "7" in rejected[0][0] and "9" in rejected[1][0]


@pytest.mark.xfail(strict=True, reason="memory is wired into the loop in Task 5")
def test_resume_keeps_memory_and_runs(tmp_path, summary):
    """Review Focus 1: a crash during run 2, then a rerun on the same results dir: no run repeated or lost,
    and the memory written in try 1 is still there."""
    from mh3._deps import read_rows
    from mh3.agent.memory import TrackMemory
    ok = fake_runner(0.82)

    def crash_on_second(config, track, seed=0, **kw):
        if ok.seen:
            raise KeyboardInterrupt  # the process dies in the middle of run 2
        return ok(config, track, seed, **kw)

    first = [call("run_experiment", card(), 0), call("run_experiment", card(lr="0.0001"), 1)]
    loop = make_v2(tmp_path, summary, script({"main": [first], "critic": [go(), go()]}), crash_on_second, tries=2)
    with pytest.raises(KeyboardInterrupt):
        loop.run_track()
    assert len(read_rows("B2", str(tmp_path / "res"))) == 1

    again = [call("run_experiment", card(lr="0.0001"), 0), call("finish", {"summary": "budget spent"}, 1)]
    make_v2(tmp_path, summary, script({"main": [again], "critic": [go()]}), fake_runner(0.80), tries=2).run_track()
    rows = read_rows("B2", str(tmp_path / "res"))
    assert [r["try"] for r in rows] == [1, 2]
    assert rows[1]["config"]["lr"] == pytest.approx(0.0001)
    assert any(e["try"] == 1 for e in TrackMemory.for_track(str(tmp_path / "res"), "B2").entries())
