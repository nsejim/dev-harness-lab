# Skill: explainer

Turns one engine result into a short, plain-language explanation for the
applicant.

- **Input**: the case input plus the engine result `{decision, ratio, reasons}`.
- **Output**: JSON matching `output.schema.json`: `{decision, reasons, text}`.
- **Must**: state the same decision as the engine, carry every reason code
  unchanged, and give the ratio as a percentage when there is one.
- **Must not**: invent reasons, soften a decline, or mention any real lender or
  rule.
- **Mode**: deterministic templates (`explainer.py`). An LLM mode may come later
  behind an environment variable (spec 0001, D4).
- **Threshold**: the share of cases that must pass evaluation, in `threshold`.
