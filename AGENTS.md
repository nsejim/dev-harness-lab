# AGENTS.md: rules for every coding agent

This repository is a **training lab**. It holds an invented "loan affordability"
engine, one toy agent skill and four invented cases. Its purpose is to exercise
a harness: any tool proposes a change, the same checks run, and only green
merges.

## Hard rules

1. **Toy content only.** Never add real credit rules, real data, or material,
   names or code from any real project or organisation.
2. **Work on a branch and open a pull request.** You cannot push to `main`.
   Name the branch after your tool: `claude/<topic>` or `codex/<topic>`.
3. **Stay in your lane** (table below). A pull request that touches a folder
   outside its lane is blocked by the `harness` check.
4. **Never merge, and never try to bypass a red check.** Green pull requests
   merge themselves. If `harness` is red, fix the cause.
5. **Run the test command before you push.**

## Lanes

| Branch prefix | May change | Owner |
|---|---|---|
| `claude/`, `codex/` | `engine/`, `skills/`, except each skill's `SKILL.md`, `threshold` and `output.schema.json` | logic (builders) |
| `studio/` | `cases/`, each skill's `SKILL.md`, `threshold`, `output.schema.json`, and `studio/` | the expert, through the studio |
| `harness/` | everything | harness engineer |

**The answer key needs a sign-off.** Cases, each skill's `SKILL.md`,
`threshold` and `output.schema.json`, `studio/*/pack.json`, and the signed
numbers `studio/*/limits.json` (an organisation's limits) and
`studio/*/settings.json` (an expert's own, never looser: spec 0006) are the
answer key. A pull request that changes one of them, in any lane, must carry a
`studio/<pack>/signoff.json` naming that exact version of the file
(`bin/vv sign --pack <pack> --by <name> <file>...`; an organisation pack is
signed once per role, with `--role`), or `harness` is red.
Builders build against the answer key; they do not edit it (spec 0004).
`studio/toy-loans/` is the signed pack for the `explainer` skill. `bin/vv run`
also checks that every pack is ready (`bin/vv pack`), and fails if any
**harm** case fails, whatever the threshold. A harm case may list words the
answer must never contain (`expected.must_not_say`). A case the skill does
not pass yet can be signed as **waiting** for a builder (`"waiting"` in the
pack): it is shown but does not turn the run red, and a builder's job is to
make it pass. What a studio must produce: `docs/studio-contract.md`.

Anything else (`harness/`, `deploy/`, `.github/`, `docs/`, `bin/`, this file,
`CLAUDE.md`) belongs to the harness lane. Any other branch prefix is refused.
The map lives in `harness/lanes.json`.

## The test command

```
bin/vv run --case <id>   # one case, seconds
bin/vv run               # all cases: engine + agent evaluation + API contract
bin/vv sign --pack P --by NAME FILE...   # sign answer-key files (studio/P/signoff.json)
bin/vv import FILE                       # write and sign a change the expert signed in the studio
bin/vv interview --persona DIR --pack FILE   # test an interviewer's pack against a scripted expert
bin/vv serve             # the engine API on http://localhost:8000 (VV_PORT to change)
```

`bin/vv run` runs inside the lab's Docker image when Docker works (falling back
to the machine's own `python3` 3.10+, stdlib only, if it does not or if the
image cannot build). `bin/vv lanes` always runs on the host, because it needs
git. `VV_NATIVE=1` forces `python3`. The result is the
same either way. The exit code is non-zero if any case fails or the agent is
under its threshold. Results are written to `out/scores.md` and
`out/scores.json`, and each disagreement in plain words to `out/results.md`.

## Layout

| Folder | What |
|---|---|
| `cases/<id>.json` | `{id, input, expected: {decision, ratio, reasons}}`, shared by engine, agent and UI checks |
| `engine/` | `affordability.py` (the engine), `api.py` (HTTP API) and `openapi.json` (its contract) |
| `skills/<name>/` | one folder per agent skill: `SKILL.md`, `allowed-tools`, `output.schema.json`, `threshold`, code |
| `harness/` | `vv.py`, scorers, lane check |
| `deploy/` | Docker image |
| `docs/specs/` | specifications: read `0001-dev-harness-lab.md` for the design |

## The toy domain

`ratio = (monthly_debts + new_loan_payment) / monthly_income`, rounded to 4
places. `monthly_income` missing or ≤ 0 → `refer` (`NO_INCOME`).
`ratio ≤ max_ratio` → `approve` (`RATIO_WITHIN_LIMIT`), otherwise `decline`
(`RATIO_OVER_LIMIT`). `max_ratio` is signed, not coded: the organisation's
limit is in `studio/toy-org/limits.json`, and the expert may set a stricter
one in `studio/toy-loans/settings.json` (spec 0006). Both are invented.

Changing a case's `expected` is not allowed in the logic lane: it goes
through the `studio/` lane with a sign-off. If you think a case is wrong, say
so in your pull request.

## The API contract

`engine/openapi.json` is the contract between the engine and any UI. Changing
the API means changing `openapi.json` in the same pull request. `bin/vv run`
calls every operation it declares and checks the responses against it, so a
response that drifts from the contract, or an operation without a test, turns
the check red.
