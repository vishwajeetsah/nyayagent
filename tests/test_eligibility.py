from nyayagent.eligibility import check_eligibility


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
