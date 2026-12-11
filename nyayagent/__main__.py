"""CLI: python -m nyayagent "my employer has not paid my salary for 3 months" """
from __future__ import annotations

import argparse
import sys

from .agent import NyayAgent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="nyayagent",
        description="Agentic legal-aid assistant: classify a problem, check "
                    "Section 12 eligibility, get a document checklist and next steps.")
    parser.add_argument("problem", nargs="+", help="Your problem in plain language (English/Hinglish)")
    parser.add_argument("--income", type=float, default=None, help="Annual income in INR")
    parser.add_argument("--state", default=None, help="State, e.g. 'Madhya Pradesh'")
    parser.add_argument("--groups", default="", help="Comma-separated Section 12 groups, e.g. woman_child,sc_st")
    parser.add_argument("--simplify", action="store_true",
                        help="Simplify wording via Google Gemini (needs GEMINI_API_KEY)")
    args = parser.parse_args(argv)

    agent = NyayAgent()
    out = agent.run(" ".join(args.problem),
                    groups=[g.strip() for g in args.groups.split(",") if g.strip()],
                    annual_income_inr=args.income, state=args.state,
                    simplify=args.simplify)
    print(out["action_plan"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
