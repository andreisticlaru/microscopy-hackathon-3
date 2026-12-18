"""Router (model choice per role) and UsageMeter (cost per call) on their own: no API key, no network."""

import pytest

from mh3.agent.models import LADDER, Router, UsageMeter


def meter_with(rows):
    m = UsageMeter()
    m.calls.extend(rows)
    return m


def row(role, model, tin=100, tout=10, cost=0.001, seconds=1.0, error=None):
    if error:
        return {"role": role, "model": model, "seconds": seconds, "error": error}
    return {"role": role, "model": model, "seconds": seconds, "tokens_in": tin, "tokens_out": tout,
            "cache_read": 0, "cost_usd": cost}


# ---------------------------------------------------------------- Router.choose (Task 12, F1)

def test_choose_sets_next_model():
    r = Router("B3")
    assert r.pick("researcher") == "claude-sonnet-5-5"  # B3_DEFAULTS stay the starting point
    reply = r.choose("researcher", "claude-opus-5-5", "stopped after 2 calls twice")
    assert "claude-opus-5-5" in reply and "researcher" in reply
    assert r.pick("researcher") == "claude-opus-5-5"
    chosen = [e for e in r.log if e.get("by") == "main agent"]
    assert chosen and chosen[0] == {"role": "researcher", "model": "claude-opus-5-5",
                                    "why": "stopped after 2 calls twice", "by": "main agent",
                                    "time": chosen[0]["time"]}
    # the pick that follows says where the model came from and repeats the reason
    assert r.log[-1]["by"] == "main agent" and "main agent" in r.log[-1]["why"]
    assert "stopped after 2 calls twice" in r.log[-1]["why"]
    assert r.pick("critic") == "claude-sonnet-5-5"  # other roles keep their model


def test_choose_replaces_user_choice_and_escalation_applies_on_top():
    r = Router("B3", role_models={"analyst": "claude-opus-5-5"})
    r.failed("analyst")
    r.choose("analyst", "claude-haiku-5-5", "routine numbers")
    assert r.pick("analyst") == "claude-haiku-5-5"  # a choice resets the failure streak
    r.failed("analyst")
    assert r.pick("analyst") == "claude-sonnet-5-5"  # one step up after a failure, as for any start model
    assert "routine numbers" in r.log[-1]["why"] and "escalated" in r.log[-1]["why"]
    assert r.log[-1].get("by") != "main agent"  # the model used is no longer the one the agent chose
    r.succeeded("analyst")
    assert r.pick("analyst") == "claude-haiku-5-5"


def test_b2_choose_refused():
    r = Router("B2")
    reply = r.choose("researcher", "claude-haiku-5-5", "cheaper")
    assert "B2 uses one model for every role" in reply
    assert r.pick("researcher") == "claude-opus-5-5" and not any(e.get("by") for e in r.log)


def test_choose_unknown_model_refused():
    r = Router("B3")
    reply = r.choose("critic", "gpt-9", "a second view")
    assert "gpt-9" in reply and all(m in reply for m in LADDER)
    assert r.pick("critic") == "claude-sonnet-5-5" and len(r.log) == 1


def test_choose_main_refused():
    r = Router("B3")
    reply = r.choose("main", "claude-haiku-5-5", "save money")
    assert "main" in reply and r.pick("main") == "claude-opus-5-5"
    assert "Unknown role" in r.choose("reviewer", "claude-haiku-5-5", "x")
    assert "reason" in r.choose("critic", "claude-haiku-5-5", "  ")
    assert not any(e.get("by") for e in r.log)


@pytest.mark.parametrize("args", [("main", "claude-haiku-5-5", "x"), ("critic", "gpt-9", "x"),
                                  ("reviewer", "claude-haiku-5-5", "x"), ("critic", "claude-haiku-5-5", ""),
                                  ("critic", "claude-haiku-5-5", "ok")])
def test_choose_replies_are_plain(args):
    for track in ("B2", "B3"):
        reply = Router(track).choose(*args)
        assert reply and " - " not in reply and "—" not in reply and "–" not in reply
        assert not any(w in reply.lower() for w in ("better", "worse", "best", "good", "bad", "cheap", "strong"))


# ---------------------------------------------------------------- Router.stats (Task 12, F1)

def fake_rows():
    return [row("researcher", "claude-sonnet-5-5", 100, 10, 0.0012, 2.0),
            row("researcher", "claude-sonnet-5-5", 200, 20, 0.0024, 3.0),
            row("researcher", "claude-sonnet-5-5", error="RateLimitError: 429", seconds=0.5),
            row("researcher", "claude-opus-5-5", 300, 30, 0.0018, 4.0),
            row("critic", "claude-sonnet-5-5", 50, 5, 0.0001, 1.0),
            row("main", "claude-opus-5-5", 1000, 100, 0.006, 5.0)]


def test_stats_counts():
    r = Router("B3", meter=meter_with(fake_rows()))
    r.note("researcher", "claude-sonnet-5-5", calls_used=2, limit=10)
    r.note("researcher", "claude-sonnet-5-5", calls_used=2, limit=10)
    r.note("critic", "claude-sonnet-5-5", rejected_cards=1, calls_used=1, limit=3)
    s = r.stats()
    son = s["researcher"]["claude-sonnet-5-5"]
    assert son == {"calls": 3, "errors": 1, "rejected_cards": 0, "tokens": 330, "seconds": 5.5,
                   "cost_usd": pytest.approx(0.0036), "calls_used_of_limit": ["2/10", "2/10"]}
    assert s["researcher"]["claude-opus-5-5"]["calls"] == 1 and s["researcher"]["claude-opus-5-5"]["tokens"] == 330
    assert s["researcher"]["claude-opus-5-5"]["calls_used_of_limit"] == []
    assert s["critic"]["claude-sonnet-5-5"]["rejected_cards"] == 1
    assert s["critic"]["claude-sonnet-5-5"]["calls_used_of_limit"] == ["1/3"]
    assert s["main"]["claude-opus-5-5"]["cost_usd"] == pytest.approx(0.006)


def test_note_defaults_to_last_picked_model():
    r = Router("B3", meter=UsageMeter())
    r.pick("analyst")
    r.note("analyst", rejected_cards=2)
    assert r.stats() == {"analyst": {"claude-haiku-5-5": {"calls": 0, "errors": 0, "rejected_cards": 2, "tokens": 0,
                                                          "seconds": 0.0, "cost_usd": 0.0,
                                                          "calls_used_of_limit": []}}}


def test_stats_without_meter_uses_counters_only():
    r = Router("B3")
    r.note("critic", "claude-sonnet-5-5", calls_used=3, limit=3)
    assert r.stats()["critic"]["claude-sonnet-5-5"]["calls_used_of_limit"] == ["3/3"]


def _all_keys_and_strings(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from _all_keys_and_strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _all_keys_and_strings(v)
    elif isinstance(obj, str):
        yield obj


def test_stats_have_no_scores():
    rows = fake_rows()
    rows[0]["iou_martensite"] = 0.81  # even if a row carried a score, stats must not pass it on
    r = Router("B3", meter=meter_with(rows))
    r.note("researcher", "claude-sonnet-5-5", rejected_cards=1, calls_used=2, limit=10)
    words = [w.lower() for w in _all_keys_and_strings(r.stats())]
    assert words and not any(bad in w for w in words for bad in ("iou", "score", "frac_mae", "val"))
