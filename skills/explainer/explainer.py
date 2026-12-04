"""Deterministic toy agent: explains an engine result. Invented wording."""

TEMPLATES = {
    "approve": "Approved: your monthly commitments would be {pct} of your income, within the limit.",
    "decline": "Declined: your monthly commitments would be {pct} of your income, over the limit.",
    "refer": "Referred for review: no monthly income was given, so the ratio cannot be computed.",
}


def explain(inp: dict, result: dict) -> dict:
    ratio = result.get("ratio")
    pct = f"{ratio * 100:.1f}%" if ratio is not None else ""
    text = TEMPLATES[result["decision"]].format(pct=pct)
    text += " Reasons: " + ", ".join(result["reasons"]) + "."
    return {"decision": result["decision"], "reasons": list(result["reasons"]), "text": text}
