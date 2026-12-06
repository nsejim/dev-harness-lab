"""Deterministic toy agent: explains an engine result. Invented wording."""

TEMPLATES = {
    "approve": "Approved: your monthly commitments would be {pct} of your income, within the limit.",
    "decline": "Declined: your monthly commitments would be {pct} of your income, over the limit.",
    "refer": "Referred for review: no monthly income was given, so the ratio cannot be computed.",
}


def explain(inp: dict, result: dict) -> dict:
    ratio = result.get("ratio")
    pct = f"{ratio * 100:.1f}%" if ratio is not None else ""
    # The reason is said in plain words by the template; the codes stay in
    # `reasons`, for machines (SKILL.md, never-line n4).
    text = TEMPLATES[result["decision"]].format(pct=pct)
    return {"decision": result["decision"], "reasons": list(result["reasons"]), "text": text}
