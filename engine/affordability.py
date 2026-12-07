"""Invented loan-affordability engine. Toy rules, no real credit logic."""

import json
from pathlib import Path

STUDIO = Path(__file__).resolve().parent.parent / "studio"
EXPERT = "toy-loans"  # one expert pack serves every application (routing is a non-goal of spec 0006)


def load_rules() -> dict:
    """The limit in force (spec 0006 §5.1): the expert's own signed setting if
    there is one, never above the organisation's signed limit."""
    pack = json.loads((STUDIO / EXPERT / "pack.json").read_text())
    org = json.loads((STUDIO / pack["within"] / "limits.json").read_text())["limits"]["max_ratio"]["value"]
    settings = STUDIO / EXPERT / "settings.json"
    own = json.loads(settings.read_text())["settings"].get("max_ratio") if settings.exists() else None
    return {"max_ratio": org if own is None else min(own, org)}


RULES = load_rules()


def decide(inp: dict) -> dict:
    income = inp.get("monthly_income")
    if not isinstance(income, (int, float)) or income <= 0:
        return {"decision": "refer", "ratio": None, "reasons": ["NO_INCOME"]}

    ratio = round((inp["monthly_debts"] + inp["new_loan_payment"]) / income, 4)
    if ratio <= RULES["max_ratio"]:
        return {"decision": "approve", "ratio": ratio, "reasons": ["RATIO_WITHIN_LIMIT"]}
    return {"decision": "decline", "ratio": ratio, "reasons": ["RATIO_OVER_LIMIT"]}
