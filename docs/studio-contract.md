# The studio contract

What any studio must produce for this bench, and what it gets back. A studio
is anything that helps an expert write a **signed pack**: a guided app, an
assistant, or a person with a text editor (the first pack, `toy-loans`, was
written that way). The bench does not trust the studio: it checks what
arrives. Design and reasons: [spec 0004](specs/0004-expert-studio.md).

Toy content only (AGENTS.md rule 1).

## 1. What a studio sends

One pull request, from a branch named `studio/<pack>`, that changes only:

| File | Holds | Format |
|---|---|---|
| `cases/<id>.json` | one case: input and the right answer | `Case` in [`engine/openapi.json`](../engine/openapi.json) |
| `skills/<skill>/SKILL.md` | the assistant's job | sections `## Job`, `## Must`, `## Must not`, `## Tone`, `## A good answer`, `## A bad answer` |
| `skills/<skill>/threshold` | the pass bar: share of cases the skill must pass | a number, 0 < t ≤ 1 |
| `skills/<skill>/output.schema.json` | the skill's output format | JSON Schema; `properties.decision.enum` lists the possible answers |
| `studio/<pack>/pack.json` | what the expert said, linked | [`harness/pack.schema.json`](../harness/pack.schema.json), spec 0004 §5.7 |
| `studio/<pack>/signoff.json` | who signed, when, each file's sha256, *chosen* or *accepted* | [`harness/signoff.schema.json`](../harness/signoff.schema.json) |
| `studio/<org>/limits.json` | an organisation's limits: for each, its value, whether lower or higher is stricter, what it means; and why | `{"limits": {key: {value, stricter, what}}, "reason"}`, [spec 0006](specs/0006-experts-sign.md) §5.1 |
| `studio/<pack>/settings.json` (optional) | an expert's own value for a limit their organisation set, never looser; and why | `{"settings": {key: value}, "reason"}`; the pack names its organisation in `pack.json` (`"within"`) |

Anything else in the pull request turns the `harness` check red (lane check,
[`harness/lanes.json`](../harness/lanes.json)). The skill's code is never part
of a pack: builders write it.

### A change, from the studio's change mode

The studio can also send a **change** to a signed pack (spec 0006 X6): the
files as they should be after the change, each marked *chosen* or *accepted*,
the expert's reason and their signature. `bin/vv import FILE` writes them and
signs each in `studio/<pack>/signoff.json` under the expert's name, with the
reason and who submitted it (default: `git config user.name`). It refuses a
change the expert did not sign, one without a reason, a file outside the
`studio/` lane, and a change made on a pack that has moved since the studio
page was baked. Each signed item records who signed it, when, and why.

### In `pack.json`, per case

```json
"c05-far-over": {"kind": "harm", "rules": ["r1"], "never": ["n1"]}
```

| Field | Meaning | Required |
|---|---|---|
| `kind` | `typical`, `edge` or `harm`; harm cases must pass at 100% | yes |
| `rules`, `never` | which rules and never-lines the case tests | yes (may be empty) |
| `not_on` + `why` | channels the case is not checked on (today: `"screen"`), and why | no; `why` required with it |
| `waiting` | the case is new and today's skill fails it: what the builder must do | no; see §3 |

### Signing

An **organisation pack** (`"kind": "organisation"` in `pack.json`, spec 0006
§5.2) holds the organisation's limits (`limits.json`), its never-lines and
its own cases (harm only, 100%). It names at least two `signer_roles` and is
signed once per role: `bin/vv sign --pack <org> --by <name> --role "<role>"
<file>...` writes `studio/<org>/signoff.<role>.json`. An expert pack names its
organisation (`"within"`); its cases may not contradict the organisation's.

`bin/vv sign --pack <pack> --by <name> [--accepted] <file>...` records the
sha256 of each file as it stands. Change a file after signing and the check
is red until it is signed again. Mark `--accepted` what the expert accepted
as a suggestion rather than chose: the bench warns when that is more than
half the pack (the pack may be the assistant's opinion, signed).

## 2. What the bench checks

On every pull request, in the `harness` check:

| Check | Red when |
|---|---|
| lanes | a file outside the `studio/` lane changed |
| sign-off | an answer-key file changed without a sign-off naming its current sha256 |
| readiness (`bin/vv pack`) | any of the 8 conditions of spec 0004 §5.8 is unmet, printed in plain words |
| limits (`bin/vv run`, `bin/vv pack`) | an expert setting is looser than the organisation's limit, is not a limit the organisation set, or has no reason; a pack sits `within` an organisation with no signed limits (spec 0006) |
| scores (`bin/vv run`) | an active case fails on the engine; the skill is under its threshold; an active harm case fails; the API drifts from its contract |

A pack on `main` is therefore ready and signed (**layer 1**), and a merged
studio pull request is **layer 2**.

## 3. A new expectation: waiting cases

An expert who asks for something today's skill does not do yet would turn
the run red, and builders may not add cases. So a case can be signed as
**waiting**:

```json
"c10-…": {"kind": "harm", "rules": ["r1"], "never": ["n4"],
          "waiting": "the explanation must not show internal codes"}
```

A waiting case is scored and shown, but its engine and agent failures do not
turn the run red. Its API contract checks still do. The loop then takes three
pull requests:

1. **studio**: adds the case, `waiting`, signed. Green; `vv run` shows
   `⏳ c10-… waits for a builder`.
2. **builder** (`claude/` or `codex/`): changes the skill's code. Green; `vv
   run` shows `✔ c10-… now passes: the expert can mark it active`.
3. **studio**: removes `waiting`, signs again. Green only if the case passes.

**Layer 3** (done in the loop) is reached when nothing waits and everything
is green: `vv run` prints `✅ nothing waits for a builder`.

## 4. What a studio reads back

| Where | What |
|---|---|
| `out/results.md` (in the pull request comment once the workflow shows it) | each disagreement in plain words: the situation, what the expert said, what the AI said, why they disagree, and the decision to take |
| the pull request's `harness` check | green or red, with the reason in plain words |
| `out/scores.json`, `out/scores.md` | per case: expected, got, the gap; harm and waiting counts; the pack's readiness lines; the loop lines |
| the published `/vv` page | the same, for `main` |

## Tracing a pack back to the interview (optional)

A pack may carry `from`: for each rule, never-line and `areas_none` area,
the ids of the interview statements it came from. The bench uses it to test
interviewers against scripted experts (`bin/vv interview`, spec 0004 §5.12):
nothing the expert said may be lost, and nothing they did not say may be
inserted.

A produced pack may also carry `role_sheets`: for each role, notes the
expert gave about that role only (`{"A": [{"id": "A-n1", "text": "…"}]}`),
traced in `from` like the rest. They are not part of the signed method
(spec 0005 §5.1); the bench checks that none was turned into a method rule.
