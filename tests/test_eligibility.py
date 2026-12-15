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


def test_negative_income_rejected():
    with pytest.raises(ValueError):
        check_eligibility(annual_income_inr=-1, state="Madhya Pradesh")


def test_state_name_normalised():
    out = check_eligibility(annual_income_inr=120_000, state="  madhya   pradesh ")
    assert out["eligible"] is True
    assert out["income_limit_inr"] == STATE_INCOME_LIMITS_INR["Madhya Pradesh"]
