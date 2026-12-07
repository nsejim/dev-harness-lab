# Specifications

Every feature starts here as a written spec, approved before code is written:
**intent · constraints · evidence**.

1. **Evidence first.** Read what exists and probe the systems involved, before
   proposing anything.
2. **Write the spec** from [TEMPLATE.md](TEMPLATE.md). Decisions that belong to
   the owner are listed with options and a recommendation, not guessed.
3. **Build against it**, correcting the spec, with a date and what was found,
   whenever reality contradicts it.
4. **Close it out**: status, commits, this table.

Statuses: `draft` · `approved` · `building` · `shipped` · `abandoned`.

| # | Spec | Status | Summary |
|---|---|---|---|
| 0001 | [Dev harness lab](0001-dev-harness-lab.md) | building | Toy project to learn and measure the harness: any AI tool proposes a change, the same checks run, green merges and publishes. |
| 0003 | [Documents in, recommendation out](0003-documents-and-recommendation.md) | draft | Invented payslips and bank statements instead of typed numbers: AI reads them and shows its sources, rules cross-check them, the engine still decides, AI suggests only re-checked options. Built on generated ground truth (oracles). |
| 0004 | [Expert studio (toy)](0004-expert-studio.md) | building (bench: B1–B5; product deferred) | A simple web studio guides a non-technical expert to produce a **signed pack**: the answer key, the skill's job description and pass bar, and their signature. The harness checks the pack is complete and tests AI-built skills against it. Proven first on the toy loan domain. |
| 0005 | [First real experts (W8) on a toy shortlist](0005-shortlist-w8.md) | approved | People who really shortlist candidates try the conversational studio on an invented job. We measure where they get stuck, how long a signed pack takes, and how much of it is theirs. Their pack stays private; only anonymised findings come back. |
| 0006 | [Experts sign by themselves, and the organisation pack](0006-experts-sign.md) | approved | When an expert changes their judgement, they change it in the studio, give a reason and sign; that one signed change is checked and goes live without anyone editing files for them. The organisation's limits become a signed pack too, which no expert may loosen. |
