"""Agent tools. Each tool is a plain function with a declared schema so the
planner (rule-based or Gemini-backed) can compose them."""
from __future__ import annotations

from .classifier import IssueClassifier
from .eligibility import check_eligibility
from .knowledge import document_checklist, next_steps

_classifier: IssueClassifier | None = None


def _get_classifier() -> IssueClassifier:
    global _classifier
    if _classifier is None:
        _classifier = IssueClassifier()
    return _classifier


def classify_issue(text: str) -> dict:
    """Classify a plain-language problem into a legal-aid category."""
    return _get_classifier().predict(text)


def eligibility_check(groups: list[str] | None = None,
                      annual_income_inr: float | None = None,
                      state: str | None = None) -> dict:
    """Check Section 12 free-legal-aid eligibility."""
    return check_eligibility(groups, annual_income_inr, state)


def checklist(category: str) -> dict:
    """Documents to carry to the DLSA for this category."""
    return {"category": category, "documents": document_checklist(category)}


def steps(category: str) -> dict:
    """Step-by-step DLSA process for this category."""
    return {"category": category, "steps": next_steps(category)}


TOOL_REGISTRY = {
    "classify_issue": classify_issue,
    "eligibility_check": eligibility_check,
    "document_checklist": checklist,
    "next_steps": steps,
}

# Map a classified category to Section 12 groups that are implied by the
# matter itself (the agent still asks/confirms in a real deployment).
CATEGORY_SECTION12_HINTS = {
    "women_child": ["woman_child"],
    "disability": ["disability"],
    "disaster_atrocity": ["disaster_atrocity"],
    "labour": ["industrial_workman"],
}
