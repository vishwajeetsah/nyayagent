"""Agentic layer: planner-executor with tool use and conversation memory.

Plan for every citizen query:
  1. classify_issue      -> ML category + confidence
  2. eligibility_check   -> Section 12 basis (category hints + income)
  3. document_checklist  -> documents to carry
  4. next_steps          -> DLSA process
The executor runs the plan, records every tool call in memory, and returns a
structured action plan. An optional Gemini hook can simplify the wording.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .categories import CATEGORIES
from .gemini_hook import simplify_with_gemini
from .tools import CATEGORY_SECTION12_HINTS, TOOL_REGISTRY


@dataclass
class Turn:
    user_text: str
    plan: list[str]
    tool_results: dict
    action_plan: str


@dataclass
class NyayAgent:
    memory: list[Turn] = field(default_factory=list)

    def plan(self, text: str) -> list[str]:
        return ["classify_issue", "eligibility_check", "document_checklist", "next_steps"]

    def run(self, text: str, groups: list[str] | None = None,
            annual_income_inr: float | None = None, state: str | None = None,
            simplify: bool = False) -> dict:
        plan = self.plan(text)
        results: dict = {}

        results["classify_issue"] = TOOL_REGISTRY["classify_issue"](text)
        category = results["classify_issue"]["category"]

        # Validate before merging: a bare string ("woman_child") would
        # otherwise crash on string + list (or be iterated character by
        # character), and a tuple is valid for check_eligibility but
        # cannot be added to the hint list. Fail with the same clear
        # message the eligibility check gives.
        if groups is not None and not isinstance(groups, (list, tuple)):
            raise ValueError(
                "groups must be a list of Section 12 group keys, "
                "e.g. ['woman_child']")
        hinted = CATEGORY_SECTION12_HINTS.get(category, [])
        merged_groups = list(dict.fromkeys(list(groups or []) + hinted))
        results["eligibility_check"] = TOOL_REGISTRY["eligibility_check"](
            groups=merged_groups, annual_income_inr=annual_income_inr, state=state)
        results["document_checklist"] = TOOL_REGISTRY["document_checklist"](category)
        results["next_steps"] = TOOL_REGISTRY["next_steps"](category)

        action_plan = self._render(text, category, results)
        if simplify:
            simplified = simplify_with_gemini(action_plan)
            if simplified:
                action_plan = simplified

        self.memory.append(Turn(text, plan, results, action_plan))
        return {"plan": plan, "category": category, "results": results,
                "action_plan": action_plan, "memory_turns": len(self.memory)}

    @staticmethod
    def _render(text: str, category: str, results: dict) -> str:
        cls = results["classify_issue"]
        elig = results["eligibility_check"]
        docs = results["document_checklist"]["documents"]
        steps = results["next_steps"]["steps"]
        lines = [
            "NyayAgent — Legal Aid Action Plan",
            "=" * 36,
            f"Your problem: {text}",
            f"Category: {CATEGORIES.get(category, category)} "
            f"(confidence {cls['confidence']:.0%})",
            "Also considered: " + ", ".join(
                f"{t['category']} {t['confidence']:.0%}" for t in cls["top3"][1:]),
            "",
            f"Free legal aid eligibility: "
            f"{'YES' if elig['eligible'] else ('CHECK INCOME' if elig['eligible'] is None else 'LIKELY NO')}",
        ]
        lines += [f"  - {b}" for b in elig["basis"]]
        lines.append(f"  Note: {elig['note']}")
        lines += ["", "Documents to carry:"]
        lines += [f"  [ ] {d}" for d in docs]
        lines += ["", "Next steps:"]
        lines += [f"  {i}. {s}" for i, s in enumerate(steps, 1)]
        lines += ["", "Final eligibility and advocate assignment rest with the "
                      "District Legal Services Authority (DLSA)."]
        return "\n".join(lines)
