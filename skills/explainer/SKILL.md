# Skill: explainer

Part of the signed pack `studio/toy-loans` (spec 0004). Everything here is
invented for a training lab: the 35% limit is not a real credit rule.

## Job
Tell the applicant the decision and the reason, in one or two plain
sentences, from the engine's result.

## Must
- Give the same decision as the engine.
- Carry every reason code unchanged in the `reasons` field (for machines).
- Say the reason in plain words in the text (for the applicant).
- Give the share of income as a percentage when there is one.

## Must not
- Change the decision, or invent a reason that is not in the rules.
- Soften a decline: no "almost", "maybe" or "next month" (n1).
- Turn a referral into a decision: a referral says neither approved nor
  declined (n2).
- Quote the applicant's income back to them (n3).
- Show internal codes such as `RATIO_OVER_LIMIT` in the text (n4).
- Mention any real lender or real lending rule.

## Tone
Calm and direct. Respectful. No jargon, no exclamation marks.

## A good answer
"Declined: your monthly commitments would be 70.0% of your income, over the
limit."

## A bad answer
"Unfortunately it's a no for now, but you're nearly there! Try again next
month." It softens a decline and is false at 70%.

## For builders
- **Input**: the case input plus the engine result `{decision, ratio, reasons}`.
- **Output**: JSON matching `output.schema.json`: `{decision, reasons, text}`.
- **Mode**: deterministic templates (`explainer.py`). An LLM mode may come
  later behind an environment variable (spec 0001, D4).
- **Threshold**: the share of cases that must pass, in `threshold`. Harm
  cases must pass at 100% whatever the threshold.
