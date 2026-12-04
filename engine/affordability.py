"""Invented loan-affordability engine. Toy rules, no real credit logic."""

import json
from pathlib import Path

RULES = json.loads((Path(__file__).parent / "rules.json").read_text())


def decide(inp: dict) -> dict:
    income = inp.get("monthly_income")
    if not isinstance(income, (int, float)) or income <= 0:
        return {"decision": "refer", "ratio": None, "reasons": ["NO_INCOME"]}

    ratio = round((inp["monthly_debts"] + inp["new_loan_payment"]) / income, 4)
    if ratio <= RULES["max_ratio"]:
        return {"decision": "approve", "ratio": ratio, "reasons": ["RATIO_WITHIN_LIMIT"]}
    return {"decision": "decline", "ratio": ratio, "reasons": ["RATIO_OVER_LIMIT"]}
