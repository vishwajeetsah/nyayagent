import pytest

from nyayagent.eligibility import STATE_INCOME_LIMITS_INR, check_eligibility


def test_woman_child_always_eligible():
    out = check_eligibility(groups=["woman_child"], annual_income_inr=5_000_000)
    assert out["eligible"] is True


def test_income_below_limit_eligible():
    out = check_eligibility(annual_income_inr=120_000, state="Madhya Pradesh")
    assert out["eligible"] is True


def test_income_above_limit_not_eligible():
    out = check_eligibility(annual_income_inr=900_000, state="Madhya Pradesh")
    assert out["eligible"] is False


def test_income_unknown_is_undetermined():
    out = check_eligibility()
    assert out["eligible"] is None
    assert out["income_limit_inr"] > 0


def test_income_exactly_at_limit_not_eligible():
    # S.12(h) requires income *below* the notified limit.
    limit = STATE_INCOME_LIMITS_INR["Madhya Pradesh"]
    out = check_eligibility(annual_income_inr=limit, state="Madhya Pradesh")
    assert out["eligible"] is False
    # The note must say "at" the limit, not "above" it.
    assert out["note"].startswith("At the placeholder")


def test_negative_income_rejected():
    with pytest.raises(ValueError):
        check_eligibility(annual_income_inr=-1, state="Madhya Pradesh")


def test_state_name_normalised():
    out = check_eligibility(annual_income_inr=120_000, state="  madhya   pradesh ")
    assert out["eligible"] is True
    assert out["income_limit_inr"] == STATE_INCOME_LIMITS_INR["Madhya Pradesh"]


def test_unknown_group_rejected():
    # A mistyped key must not silently drop a S.12(a)-(g) entitlement
    # into the income test.
    with pytest.raises(ValueError):
        check_eligibility(groups=["woman"], annual_income_inr=120_000)


def test_duplicate_groups_cited_once():
    out = check_eligibility(groups=["woman_child", "woman_child"])
    assert out["eligible"] is True
    assert len(out["basis"]) == 1


def test_non_finite_income_rejected():
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError):
            check_eligibility(annual_income_inr=bad, state="Madhya Pradesh")


def test_wrong_input_types_rejected():
    # A bare string must not be iterated character by character, and
    # True must not pass as an annual income of 1 rupee.
    with pytest.raises(ValueError):
        check_eligibility(groups="woman_child")
    with pytest.raises(ValueError):
        check_eligibility(annual_income_inr=True, state="Madhya Pradesh")
    with pytest.raises(ValueError):
        check_eligibility(annual_income_inr="120000", state="Madhya Pradesh")
    with pytest.raises(ValueError):
        check_eligibility(annual_income_inr=120_000, state=123)
