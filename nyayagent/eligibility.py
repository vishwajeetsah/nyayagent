"""Section 12, Legal Services Authorities Act, 1987 eligibility logic.

Categories (a)-(h) entitle a person to free legal services. Income limits
under Section 12(h) are notified per State; the table below is a placeholder
to be replaced with the current State Legal Services Authority notification
before production use.
"""
from __future__ import annotations

import math

# Section 12 entitlement groups (simplified, plain-language keys)
SECTION_12_GROUPS = {
    "sc_st": "Member of a Scheduled Caste or Scheduled Tribe — S.12(a)",
    "trafficking_begar": "Victim of trafficking / begar — S.12(b)",
    "woman_child": "Woman or child — S.12(c)",
    "disability": "Person with disability / mental illness — S.12(d)",
    "disaster_atrocity": "Victim of disaster, ethnic/caste violence, flood, drought, earthquake or industrial disaster — S.12(e)",
    "industrial_workman": "Industrial workman — S.12(f)",
    "custody": "Person in custody (incl. protective home / juvenile home) — S.12(g)",
    "income": "Annual income below the State-notified limit — S.12(h)",
}

# Placeholder annual income limits (INR) under S.12(h); verify with the
# concerned SLSA notification. "default" applies where not listed.
STATE_INCOME_LIMITS_INR = {
    "default": 300_000,
    "Madhya Pradesh": 300_000,
    "Delhi": 300_000,
    "Maharashtra": 300_000,
    "Uttar Pradesh": 300_000,
    "Bihar": 300_000,
}


def check_eligibility(groups: list[str] | None = None,
                      annual_income_inr: float | None = None,
                      state: str | None = None) -> dict:
    """Return eligibility verdict with the statutory basis.

    Any Section 12(a)-(g) group qualifies irrespective of income.
    Otherwise Section 12(h) income test applies: income must be *below*
    the State-notified limit, so income exactly at the limit does not
    qualify on the income ground alone.

    Raises ValueError for a negative or non-finite annual income, and
    for an unknown group key: neither must silently fall through to a
    verdict (a mistyped group would otherwise drop a Section 12(a)-(g)
    entitlement into the income test unnoticed). Wrong types are also
    rejected: a bare string for ``groups`` would otherwise be iterated
    character by character, and ``True`` would pass as an income of 1.
    """
    if groups is not None and not isinstance(groups, (list, tuple)):
        raise ValueError(
            "groups must be a list of Section 12 group keys, "
            f"e.g. ['woman_child']; valid keys: {', '.join(SECTION_12_GROUPS)}")
    if state is not None and not isinstance(state, str):
        raise ValueError("state must be a string or None")
    if annual_income_inr is not None:
        if isinstance(annual_income_inr, bool) or not isinstance(
                annual_income_inr, (int, float)):
            raise ValueError("annual_income_inr must be a number")
        if not math.isfinite(annual_income_inr):
            raise ValueError("annual_income_inr must be a finite number")
        if annual_income_inr < 0:
            raise ValueError("annual_income_inr cannot be negative")
    unknown = [g for g in (groups or []) if g not in SECTION_12_GROUPS]
    if unknown:
        raise ValueError(
            f"unknown Section 12 group(s): {', '.join(map(str, unknown))}; "
            f"valid keys: {', '.join(SECTION_12_GROUPS)}")
    # Dedupe, preserving order, so a repeated group is cited once.
    groups = list(dict.fromkeys(
        g for g in (groups or []) if g != "income"))
    if groups:
        return {
            "eligible": True,
            "basis": [SECTION_12_GROUPS[g] for g in groups],
            "note": "Entitled to free legal services irrespective of income. "
                    "Final determination rests with the competent Legal Services Authority.",
        }
    # Normalise state spelling (" madhya pradesh " -> "Madhya Pradesh") so
    # user-typed input still matches the table instead of falling through
    # to the default limit unnoticed.
    state_key = " ".join((state or "").split()).title()
    limit = STATE_INCOME_LIMITS_INR.get(state_key, STATE_INCOME_LIMITS_INR["default"])
    if annual_income_inr is None:
        return {
            "eligible": None,
            "basis": [SECTION_12_GROUPS["income"]],
            "income_limit_inr": limit,
            "note": "Income not provided. Eligible under S.12(h) if annual income "
                    f"is below ₹{limit:,} (placeholder limit — verify State notification).",
        }
    eligible = annual_income_inr < limit
    if eligible:
        note = "Below the placeholder State income limit."
    elif annual_income_inr == limit:
        # S.12(h) requires income *below* the limit, so exactly at the
        # limit does not qualify — but it is not "above" it either.
        note = ("At the placeholder State income limit; S.12(h) requires "
                "income below the limit. DLSA may still consider the "
                "case — final determination rests with the Authority.")
    else:
        note = ("Above the placeholder State income limit; DLSA may still "
                "consider the case — final determination rests with the Authority.")
    return {
        "eligible": eligible,
        "basis": [SECTION_12_GROUPS["income"]],
        "income_limit_inr": limit,
        "note": note,
    }
