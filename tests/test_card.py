"""Card rules that code checks before a run (Task 9) and the card set and review schemas (Task 10).

Pure pydantic and plain functions: no model, no GPU, no network.
"""

import math

import pytest

from mh3.agent.card import HypothesisCard, card_rule_problems, keep_rule_line
from mh3.config import KEEP_MAX_FRAC_MAE_WORSE_PP, KEEP_MIN_IOU_GAIN


def card(**over):
    base = {"changes": [{"key": "lr", "value": "0.001"}],
            "hypothesis": "If lr goes down, IoU goes up, because steps are smaller.",
            "metric": "iou_martensite", "direction": "up", "expected_size": 0.01, "expected_iou_gain": 0.01,
            "falsified_if": "IoU does not rise", "own_reasoning": "smaller steps"}
    return {**base, **over}


def problems(**over):
    return card_rule_problems(HypothesisCard(**card(**over)))


def ev(passage):
    return {"passage": passage, "quote": "q", "supports": "lr", "expect": "up"}


TWO = [{"key": "lr", "value": "0.001"}, {"key": "crop", "value": 256}]


# ---------------------------------------------------------------- Task 9: the threshold rule

def test_valid_card_has_no_problems():
    assert problems() == []


def test_below_threshold_rejected():
    out = problems(expected_iou_gain=0.004)
    assert out == ["this card expects less than the keep threshold (+0.005 IoU): it cannot be kept"]


def test_exactly_at_threshold_passes():
    assert problems(expected_iou_gain=KEEP_MIN_IOU_GAIN) == []
    assert problems(expected_iou_gain=0.005) == []


def test_just_below_threshold_rejected():
    assert len(problems(expected_iou_gain=0.0049999999)) == 1


@pytest.mark.parametrize("gain", [-0.01, 0.0])
def test_zero_or_negative_gain_rejected(gain):
    assert any("keep threshold" in p for p in problems(expected_iou_gain=gain))


@pytest.mark.parametrize("gain", ["nan", "inf", "-inf", math.nan, math.inf])
def test_nan_and_inf_refused_by_schema(gain):
    with pytest.raises(ValueError):
        HypothesisCard(**card(expected_iou_gain=gain))


def test_non_finite_gain_fails_the_rule_even_without_validation():
    # model_construct skips validation; the rule still never lets NaN or inf through
    for gain in (math.nan, math.inf):
        c = HypothesisCard.model_construct(**{**card(expected_iou_gain=gain), "changes": [], "evidence": []})
        assert any("keep threshold" in p for p in card_rule_problems(c))


def test_expected_iou_gain_is_required():
    raw = card()
    del raw["expected_iou_gain"]
    with pytest.raises(ValueError):
        HypothesisCard(**raw)


# ---------------------------------------------------------------- Task 9: several changes need interactions

def test_two_changes_without_interactions_rejected():
    assert problems(changes=TWO) == ["several changes: say how they could interact"]


@pytest.mark.parametrize("blank", ["", "   \n"])
def test_two_changes_with_blank_interactions_rejected(blank):
    assert problems(changes=TWO, interactions=blank) == ["several changes: say how they could interact"]


def test_two_changes_with_interactions_pass():
    assert problems(changes=TWO, interactions="a smaller crop gives more steps per epoch at the same lr") == []


def test_one_change_needs_no_interactions():
    assert problems(interactions=None) == []


def test_same_key_twice_counts_as_two_changes():
    # the plan's rule is len(changes) > 1; a repeated key is not merged here
    same = [{"key": "lr", "value": "0.001"}, {"key": "lr", "value": "0.0001"}]
    assert problems(changes=same) == ["several changes: say how they could interact"]


# ---------------------------------------------------------------- Task 9: every passage used is cited

def test_uncited_passage_in_own_reasoning_rejected():
    assert problems(own_reasoning="W1/P2 says smaller steps help") == [
        "passage W1/P2 is used but not cited in evidence"]


def test_uncited_passage_in_hypothesis_rejected():
    out = problems(hypothesis="If lr goes down, IoU goes up, because W12/P345 reports it.")
    assert out == ["passage W12/P345 is used but not cited in evidence"]


def test_cited_passage_passes():
    assert problems(own_reasoning="W1/P2 says smaller steps help", evidence=[ev("W1/P2")]) == []


def test_cited_passage_with_spaces_passes():
    assert problems(own_reasoning="see W1/P2", evidence=[ev(" W1/P2 ")]) == []


def test_two_distinct_uncited_ids_give_two_problems_in_order():
    out = problems(hypothesis="If lr goes down (W3/P1), IoU goes up.",
                   own_reasoning="W1/P2 and again W3/P1, also W1/P2.")
    assert out == ["passage W3/P1 is used but not cited in evidence",
                   "passage W1/P2 is used but not cited in evidence"]


def test_longer_id_is_not_the_shorter_one():
    # W1/P23 cited does not cover W1/P2, and W1/P2 cited does not cover W1/P23
    assert problems(own_reasoning="W1/P2", evidence=[ev("W1/P23")]) == [
        "passage W1/P2 is used but not cited in evidence"]
    assert problems(own_reasoning="W1/P23", evidence=[ev("W1/P2")]) == [
        "passage W1/P23 is used but not cited in evidence"]


def test_all_three_rules_reported_together():
    out = problems(expected_iou_gain=0.0, changes=TWO, own_reasoning="W1/P2")
    assert len(out) == 3 and "keep threshold" in out[0] and "interact" in out[1] and "W1/P2" in out[2]


# ---------------------------------------------------------------- Task 9: ideas outside the menu, keep rule line

def test_outside_menu_defaults_to_empty_list():
    a, b = HypothesisCard(**card()), HypothesisCard(**card())
    assert a.outside_menu == [] and a.interactions is None
    a.outside_menu.append("x")
    assert b.outside_menu == []  # no shared default list


def test_outside_menu_kept():
    c = HypothesisCard(**card(outside_menu=["flips and scale without brightness"]))
    assert c.model_dump()["outside_menu"] == ["flips and scale without brightness"]


def test_new_fields_have_agent_facing_descriptions():
    props = HypothesisCard.model_json_schema()["properties"]
    assert props["expected_iou_gain"]["description"] == (
        "expected change of martensite IoU against the current reference, as you believe it")
    assert props["interactions"]["description"] == (
        "required when the card changes more than one setting: how the changes could interact")
    assert props["outside_menu"]["description"] == "ideas you would try that the menu does not offer"
    assert "expected_iou_gain" in HypothesisCard.model_json_schema()["required"]


def test_keep_rule_line_has_both_numbers():
    line = keep_rule_line()
    assert "+0.005" in line and "0.5 pp" in line
    assert f"+{KEEP_MIN_IOU_GAIN:g}" in line and f"{KEEP_MAX_FRAC_MAE_WORSE_PP:g} pp" in line
    assert " - " not in line and "\u2013" not in line and "\u2014" not in line
