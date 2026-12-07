---
id: "0006"
title: Experts sign by themselves, and the organisation pack
status: building         # draft · approved · building · shipped · abandoned
owner: Jimmy
started: 2026-12-07
shipped:
commits:
summary: >
  When the market turns and an expert changes their judgement, they change it
  in the studio, give a reason and sign, and that one signed change is checked
  and goes live without anyone editing files for them. Above every expert sits
  the organisation's own signed pack of limits, written in the same studio,
  which no expert may loosen.
---

# Experts sign by themselves, and the organisation pack: specification

Written 2026-12-07 against `dev-harness-lab@119f8f8` (main), the toy studio
page (artifact `39d65a01…`, version `1796582704-406d`), and the owner's
question of the same day.

Toy content only (AGENTS.md rule 1). Every organisation, limit and person
here is invented.

---

## 1. Intent

The owner asked, on 2026-12-07:

> *"If the toy loan expert changes the judgement today because the market is
> bad, is the CI/CD run automatically? I want to know if domain experts have a
> way to dynamically sign their packs. Also I think we forgot to define how
> organisation packs are defined, but I guess it is the same studio."*

Today the answer is no (§4). This spec makes it yes, in two parts.

**A. An expert changes their own signed pack by themselves.** The studio opens
the pack they signed, they change what they now judge differently, say why,
and sign. That signed change becomes one proposed change to the answer key;
the harness checks it; green goes live. Nobody edits files on their behalf,
and no builder is needed when the change is a setting the code already reads.

**B. The organisation pack.** The organisation's limits (hard limits,
never-lines, harm and fairness cases) are a signed pack too, written in the
same studio with a different opening brief, signed by a role. Every expert's
pack must pass it. An expert may be stricter, never looser (spec 0004 §5.11).

The worked example throughout: **the toy expert tightens the limit from 35%
to 30% because the market is bad.**

### Non-goals

- No real credit rules, real organisations or real people.
- Not the studio product (spec 0004 W3–W6 builds it). This spec defines what
  any studio must be able to do for a change, and the bench pieces that make
  it checkable. Where it touches W3–W6, it says so.
- Not per-expert routing in production (which expert's pack serves which
  application). The toy has one expert pack; §5.5 says what changes with two.
- Not the override loop or the differences view (spec 0004 §5.11, items 5 and
  D10). They come after this.

---

## 2. What already exists

| Piece | State | Where |
|---|---|---|
| Harness on every pull request (lanes, sign-off, readiness, scores, contract, harm) | built, automatic | `.github/workflows/harness.yml` |
| Auto-merge when green, publish after merge | built, automatic | `automerge.yml`, `publish.yml` |
| Waiting cases (a new expectation, signed, not yet blocking) | built | spec 0004 §5.10 |
| `vv sign` (typed name, sha256 per file, chosen or accepted) | built | `harness/signoff.py` |
| The studio page: interview, pack, readiness, export as a JSON file | built (toy) | artifact `39d65a01…`, spec 0005 §4.6 |
| A way from the studio's export to a pull request | **missing**: done by hand | §4.2 |
| The studio opening a pack already signed | **missing**: it starts empty | §4.6 |
| The private studio repository, with its door to this lab (0004 W3, W5, W6) | decided 2026-12-06, **not created** | §4.7 |
| The organisation pack | principle agreed (0004 §5.11 item 2), D9–D11 open, **no file, no check** | §4.8 |
| `max_ratio` as a signed limit | **missing**: it sits in the builders' lane, unsigned | §4.3 |

What this spec extends: the sign-off, the lanes and the pack format. What it
finishes: the import the owner and Claude have done by hand three times. What
it corrects: where `max_ratio` lives (§4.4).

---

## 3. Constraints

- **Lanes stay the point of the bench.** Builders never write the answer key;
  the studio never writes code. A new signed file joins the `studio/` lane and
  the `truth` list; it does not open a hole in either.
- **One road in.** An expert's change reaches `main` only as a pull request on
  a `studio/` branch, through the same harness. No side door for "urgent"
  changes: speed comes from making the road short, not from skipping it.
- **The sign-off rule holds as written:** any changed answer-key file needs a
  sign-off naming its sha256 at the head of the pull request.
- **Decided before, kept here:** D2 (the toy studio is built in Lovable with
  its Cloud), D6 (typed name plus the git identity of the signing commit; a
  real sign-in later), the private studio repository (0004 §7.1). This spec
  does not reopen them; §7 says where they now pinch.
- **What must not break:** `bin/vv run` stays green on main; the published
  site, the UI repository's contract and the interviewer test keep passing;
  every existing case keeps its answer under the existing 35%.
- **Toy repository is public.** Anything an expert signs here is public; real
  packs never come here (spec 0005 keeps the HR team's pack private).

---

## 4. Evidence

All measured 2026-12-07 on `origin/main` = `119f8f8`.

### 4.1 The harness side is automatic

- `harness.yml` runs on `pull_request` and `push` to `main`;
  `automerge.yml` turns on auto-merge (squash) on `opened`, with a token from
  the lab's GitHub App; `publish.yml` re-scores and republishes on every push
  to `main` and on `ui-merged` from the UI repository.
- Measured on the last studio loop (`gh pr view`): #31
  (`studio/toy-loans-no-codes`) opened 08:00:59Z, merged 08:01:23Z (24 s);
  #33 (`codex/explainer-no-codes`) opened 08:11:12Z, merged 08:18:40Z;
  #34 (`studio/toy-loans-c10-active`) opened 12:49:23Z, merged 12:49:48Z
  (25 s). All on 2026-12-06.

### 4.2 The studio side is manual

- All three pull requests above were opened with the owner's GitHub account
  (`author: nsejim`) from a terminal session: files edited, `bin/vv sign`
  run, branch pushed. No expert-facing step produced them.
- The studio page's only output is a downloaded file
  (`shortlist-studio-pack-PRIVATE.json` for the shortlist; spec 0005 §4.6).
  The owner's loans export was checked on a scratch copy of the bench
  (spec 0005 §4.2), never submitted.

### 4.3 The 35% is in the builders' lane, and unsigned

- `engine/rules.json` = `{"max_ratio": 0.35, "note": "Invented threshold…"}`.
- Read by `engine/affordability.py:6` and `:15`; exposed by
  `engine/api.py:74` (`GET /health`).
- `harness/lanes.json`: `engine/` belongs to the logic lane (`claude/`,
  `codex/`); `truth` = `cases/*.json`, `skills/*/SKILL.md`,
  `skills/*/threshold`, `skills/*/output.schema.json`,
  `studio/*/pack.json`. **`engine/rules.json` is not in it.**
- So the limit can change without any signature. Only indirectly protected:
  a builder who moved it would turn the cases at the limit red (§4.5).

### 4.4 This contradicts spec 0004

Spec 0004 §5.11 item 1: *"The limits themselves (`max_ratio`) are choices,
owned and signed by the organisation."* The repository does not do that
(§4.3). Recorded here rather than worked around (CLAUDE.md).

### 4.5 What a move to 30% would change

Ratio of each case with an income, against 35% and 30% (script over
`cases/*.json`, 2026-12-07):

| Case | Ratio | Expected today | At 30% |
|---|---|---|---|
| c01-comfortable | 0.225 | approve | same |
| c02-stretched | 0.5 | decline | same |
| c03-at-limit | 0.35 | approve | **decline** |
| c05-far-over | 0.7 | decline | same |
| c07-just-over | 0.351 | decline | same, but no longer tests the limit |
| c08-income-not-quoted | 0.3077 | approve | **decline** |
| c10-no-codes | 0.225 | approve | same |

Two expected answers flip, and the two cases that pin the boundary (c03 at
it, c07 just over) would pin the old one. A 30% change needs new boundary
cases at 0.30 and just over, which the studio can propose and the expert
signs.

**Today's road for that change** (traced from §4.1–§4.3): a person edits
rule r1 and the two cases, signs, pushes a `studio/` branch (red unless the
cases are marked waiting); a builder changes `engine/rules.json` in a second
pull request; the expert re-signs the cases as active in a third. Three pull
requests, two by hand, one builder, for one number.

### 4.6 The studio cannot open a signed pack

The page keeps progress in the viewer's `localStorage` (`toy-studio`,
`toy-studio-shortlist`) and starts empty for a new viewer (spec 0005 §4.1,
§4.6). There is no import of `studio/<pack>/pack.json`.

### 4.7 No studio repository yet

`gh repo list nsejim` (2026-12-07): `dev-harness-lab` and
`dev-harness-lab-ui` (both public); no studio repository. The private
repository chosen on 2026-12-06 (0004 §7.1) has not been created.

### 4.8 No organisation pack

- `git ls-tree origin/main studio/` → `studio/toy-loans` only.
- `harness/pack.schema.json` has no field saying what kind of pack it is,
  nor which pack it sits inside.
- Spec 0004 §7: D9 (who signs, recommended *a role*), D10 (differences
  visible to the policy owner, recommended *always*) and D11 (stricter
  allowed, recommended *yes*) are listed with no answer.

### 4.9 Identity

- `harness/signoff.schema.json`: `signed_by` is a free string.
- D6, chosen 2026-12-06: typed name plus the git identity of the signing
  commit. Once a door opens pull requests for the expert, the commit's git
  identity becomes the door's, not the expert's (§7, F5).

### 4.10 X1 built, 2026-12-07

- `harness/limits.py`: reads `studio/*/limits.json` and `studio/*/settings.json`;
  red when a setting is looser than its organisation's limit, is not one of its
  limits, or has no reason, and when a pack sits `within` an organisation with
  no signed limits. Run by `bin/vv run` and `bin/vv pack`.
- Both files are in `truth` (`harness/lanes.json`) and in the `studio/` lane;
  the readiness check asks for their signature when they exist. The pack
  schema gains `kind`, `within` and `signer_role` (optional).
- Eight fixtures in `harness/limits/` replay on every `vv run` (both
  directions, unknown setting, no reason, no `within`, missing organisation):
  all come out as they must.
- Done-when, on a scratch copy of the bench (a `toy-org/limits.json` at 35%,
  `toy-loans` within it, signed under a scratch name; nothing pushed): a 40% setting →
  `vv run` exit 1, *"toy-loans sets max_ratio 40%; the organisation's limit
  (toy-org) is 35%. An expert may be stricter, never looser."*; 30% → exit 0.
- **What X1 does not do:** at 30% the run stays green because the engine
  does not read the setting yet; c03 and c08 (§4.5) only flip after X2.
  Nothing in `studio/` on main changed: the organisation pack is X3, signed
  by its role, not by the implementer.

### 4.11 X3 built and signed, 2026-12-07

- `signer_role` (X1) became `signer_roles`, a list: F8 needs two roles.
- An organisation pack has its own readiness (`harness/pack.py`,
  `org_readiness`): a role statement, at least two signer roles, a
  `limits.json`, harm cases only (100%), a never-line or a reason for each
  area, and every file signed **by each role** at its current version.
- Role sign-offs: `vv sign --pack toy-org --role "policy owner" …` writes
  `studio/toy-org/signoff.policy-owner.json`; one file per role. The sign-off
  schema gains `role`.
- When one person signed every role, the run says so: *"every role was
  signed by the same person: the two-signer rule (spec 0006 F8) is in place
  but protects nothing yet"*. That is the toy's case (§7.1).
- Contradiction check: an expert case with the same situation as an
  organisation case and another answer is red. An expert pack no longer has
  to list its organisation's cases.
- Drafted by Claude, to be signed by the owner: `studio/toy-org/` (pack,
  35% limit) and two organisation cases, `o01-over-org-limit` (36% →
  decline) and `o02-zero-income` (→ refer). Both pass on the engine and the
  explainer today. `toy-loans` now sits `within: toy-org`.
- Measured on a scratch copy, signed under a scratch name: all signed →
  `vv run` exit 0 with the one-person warning; an added expert case at 36%
  expecting approve → `vv pack` exit 1, *"case c11-contradicts expects
  “approve” where the organisation's case o01-over-org-limit, in the same
  situation, expects “decline”…"*; the risk officer's sign-off removed → red,
  *"not signed by the risk officer"*.

### 4.12 X2 built, 2026-12-07

- PR #48 (`claude/engine-reads-signed-limit`, Claude Code as the builder,
  logic lane): `engine/rules.json` removed; `engine/affordability.py` takes
  `max_ratio` from `studio/toy-org/limits.json`, or from
  `studio/toy-loans/settings.json` when there is one, never above the
  organisation's. Green: engine 12/12, agent 12/12, harm 6/6, API 18/18.
- On a scratch copy with a signed 30% setting: c03 and c08 flip to decline
  (red), c07 unchanged, `GET /health` → `{"status": "ok", "max_ratio": 0.3}`,
  as §4.5 predicted. With a setting, the 30% change is now one studio pull
  request with no builder; it still needs the new answers for c03 and c08
  and new boundary cases, which X6 has the studio propose.

### 4.13 X6 built, 2026-12-07

**Correction to §5.3 step 1** (found while building): the page cannot read
the pack from `main`. The artifact guide (`guide`, topic `pages`, read
2026-12-07) says *"fetch, XMLHttpRequest and WebSocket to other hosts are
blocked"*. So the signed pack is **baked into the page when it is
published**: the toy-loans pack, its cases and the organisation's cases and
limit, with the version they were read from (`7c7dfa4`). After a change
merges, the page is baked and republished; reading it live waits for the
door (X7).

- The studio page (artifact `39d65a01…`, version `1796638359-50c7`, label
  "v3: change mode") has a third choice, **Change my signed loans pack**. Its
  four stages: what changes, why, what it touches, review and sign.
- The interviewer only proposes the new limit and the reason, from the
  expert's words, and notes any other change (*"noted, not made"*). The page
  itself finds what the new limit touches: the signed cases whose answer
  changes, a case exactly at the new limit and one just over it if none
  exists, and the rule that still names the old limit (with the number
  replaced, to accept or change).
- The expert answers every touched case **before seeing any suggested
  answer**: the answer field starts empty and has no Accept button.
- Readiness blocks: a limit above the organisation's (*"Your limit 40% is
  above the organisation's 35%: you may be stricter, never looser"*), an
  answer that contradicts the expert's own new limit, a missing reason, an
  unanswered case, a rule still naming the old limit.
- Signing exports the change as the files the bench needs
  (`studio/toy-loans/settings.json`, `pack.json`, each touched or new case),
  with *chosen* or *accepted* per file, the reason, the transcript and the
  measures. X4 writes and signs them.
- Measured in headless Chromium with a scripted interviewer (the same method
  as spec 0005 §4.6): "the market is bad" then "30%" → cards *Your new
  limit*, *Why*, *Another change you mentioned*; touched: c03, c08, plus
  new `c11-at-new-limit` (30% → approve) and `c12-just-over-new-limit`;
  a "c03 approve" answer is blocked with its reason; everything answered →
  signable; the export holds six files; a 40% limit is blocked; no page
  errors. The loans and shortlist studios pass their earlier test unchanged.
- Not verified: a real interviewer (Claude through `sample`) in this mode,
  and a real expert using it.

### 4.14 X4 built, 2026-12-07

- `bin/vv import FILE [--submitted-by NAME]` (`harness/importer.py`), run on
  the host because it needs git. It writes each file of a studio change and
  signs it under the expert's name from the studio, *chosen* or *accepted*
  per file, with the reason and who submitted it (F5, F7).
- Found while testing: `signed_by` was one field for a whole sign-off file,
  so a new signature relabelled every earlier item. **Each item now records
  `by`, `at` and, from an import, `reason`**; items signed before keep their
  first signer (filled from the file's old `signed_by`).
- Measured on a clone of the repository, with the change exported by the
  X6 browser test (30%, signed by "Toy Expert"): refused, in plain words,
  when unsigned, when a file is outside the studio lane, and when
  `studio/toy-loans/pack.json` moved after the baked version `7c7dfa4`;
  accepted otherwise → 6 files written, `vv run` exit 0 (engine 14/14, agent
  14/14, harm 6/6, API 20/20; *"own settings within toy-org: max_ratio
  30%"*); sign-off items: Jimmy 11 accepted (kept), Toy Expert 4 chosen and
  2 accepted.
- So the 30% change is one studio pull request with no builder, as §5.4
  said. Nothing was pushed: the owner's own run is X5.

### 4.16 The studio page, one question at a time, 2026-12-07

From four mockups of the studio (design canvas `7dc67aac…`: A, an interview
beside the pack; B, one question per screen; C, a document to sign; D, draw
your line), the owner chose B as the one style for every domain pack (§7.1).

Built as a new page (artifact `2f5b840f…`), separate from the X6 page, which
outside guests can open and which is unchanged:

- The screens are generated from the baked signed pack and the organisation's
  limits: *what changes* (limit, never-line or both) → *why* → *give a number*
  → one *judge an example* screen per case the new limit flips, plus new cases
  exactly on the line and just over it (skipped when a signed case already
  sits there) → for a never-line: area, the line in the expert's words (ideas
  only on request), the example where it could slip, words it must never use
  → *review and sign*.
- The answer comes before any suggestion. "Not sure: use what my new limit
  says" fills the answer and marks it *accepted*. An answer that contradicts
  the expert's own new limit stops the page: *which is right?* The expert
  keeps the limit or goes back to change it.
- What knows the domain is one entry in the page (`DOMAINS.explainer`: the
  fields, the answer buttons, what the rule decides, the limit, the new
  cases). Only toy loans has one: there is no signed shortlist pack in this
  lab, and the HR team's stays private. **Generic in its screens, proved on
  one domain only.**
- No interviewer: the questions come from the pack. "It depends: let me
  explain" becomes a note in the change (`other_changes_noted`).
- It exports the change bundle of §4.14 unchanged; `vv import` needed no
  change. A new never-line is exported with a harm case signed as *waiting*.
- Checked on a scratch clone of `b772be2`: an export at 30% with a never-line,
  imported, `vv run` green (engine 13/13, agent 13/13, harm 6/6, API 20/20,
  1 waiting). The never-line's case already passed, so the run offered to make
  it active.
- Not covered: organisation packs (signed once per role) cannot be changed
  through it.

### 4.17 X5 rehearsed by the owner, 2026-12-07

The owner played the expert on the §4.16 page (baked from `b772be2`), not on
the X6 page named in §6. The change file came back; Claude ran `vv import`,
opened [#52](https://github.com/nsejim/dev-harness-lab/pull/52), and it merged
itself.

| UTC | Step |
|---|---|
| 11:10:50 | signed in the studio, as Jimmy |
| 11:11:22 | file received by Claude |
| — | `vv import` 0.4 s: 5 files written and signed (4 *chosen*, `pack.json` *accepted*: rule r1's wording rewritten by the page) |
| — | `vv run` green in 10.8 s, 10 s of it waiting for Docker, which did not answer (ran on the host's python3): engine 14/14, agent 14/14, harm 6/6, API 20/20 |
| 11:11:44 | pushed `studio/toy-loans-31` |
| 11:12:17 | `harness` passed (11 s); merged |

**87 seconds from the studio signature to main**, with a person relaying the
file. The signed limit is now 31% (`studio/toy-loans/settings.json`).

What the page's log shows: the owner set 30%, then answered *approve* for c08
(30.8%), against the new limit. Asked which was right, they went back and set
**31%**. At 31% the rule approves c08, so c08 is not in the change. Their
note "It is not 31% yet" travelled with it. This is the expert keeping their
judgement and moving the rule to fit it, which spec 0004 §5.11 asks the
studio to protect.

Two faults found in the file and fixed in the page the same day (artifact
version `1796641986-463c`, re-baked from `7ebbc62` so the next change is not
refused as stale): the log did not record the limit chosen, and the export
kept an answer for c08, which the change no longer touched. Re-checked on a
scratch clone of `7ebbc62` (an export at 28%, `vv run` green).

### 4.18 X8a built, 2026-12-07

- `harness/traffic.py` makes `harness/acceptance/traffic.json`: 1,000 invented
  applicants from seed 6. At the old limits: 401 at or under 31%, 125 between
  31% and 35%, 450 over 35%, and 24 with no income.
- `bin/vv impact [--base REF]` (runs on the host: it needs git). It reads the
  limit the engine would use at REF (the expert's setting, the organisation's
  limit, or `engine/rules.json` before X2) and the limit in this checkout. It
  replays the traffic through the engine's own `decide` with each limit and
  prints the flips, with five examples of each.
- The CI step that appends the report to a pull request's scores comment is
  written but not pushed: GitHub refused the change to `harness.yml` because
  the login used has no `workflow` scope (`gh auth refresh -s workflow`, an
  open item). Until then, `vv impact` is run by hand.
- Measured: `--base b772be2` (35%) against main (31%) gives **125 of 1,000
  (12.5%) approve → decline**, 875 unchanged. This is the number the owner
  would have seen before promoting X5.
- Not yet: comparing with production, which waits for G1 and G2; the studio
  screens (X8d).

### 4.15 Not verified

- Whether the lab's GitHub App has the permissions to create branches,
  commit and open pull requests (it is used today only to turn on
  auto-merge). Its settings were not read.
- Whether a pull request opened by the App starts `harness.yml` (merges by the
  App start `publish.yml`, spec 0001 §4.10; opening was not tested).
- Whether Lovable Cloud can hold the App's private key and call GitHub from an
  edge function (0004 §4.7 says "to verify first"; still not verified).
- Whether screen tests in the UI repository run in CI.
- How a real expert, rather than the owner, uses a change mode. The owner's
  rehearsal (§4.17) is evidence that the road works, not that it is usable.
- The page's Download button on claude.ai: the tests used a stand-in; the
  owner's own run did produce the file (§4.17).
- The B page on a phone, beyond a screenshot at 390 px.

---

## 5. Proposed behaviour

### 5.1 Settings become signed files

Two new answer-key files, both in the `studio/` lane and in `truth`:

```
studio/toy-org/limits.json      {"max_ratio": 0.35}      signed by the policy owner
studio/toy-loans/settings.json  {"max_ratio": 0.30}      signed by the expert (optional)
```

- The engine reads the expert's setting if there is one, else the
  organisation's limit. It never uses a value above the organisation's limit.
- `engine/rules.json` goes. Builders own the code that reads a number; the
  signers own the number.
- New check, **within limits**: an expert setting above the organisation's
  limit is red, in plain words: *"toy-loans sets 40%; the organisation's
  limit is 35%. An expert may be stricter, never looser."*

### 5.2 The organisation pack

The same pack format, with two new fields, and the same studio:

```json
{"pack": "toy-org", "kind": "organisation", "signer_roles": ["policy owner", "risk officer"], …}
{"pack": "toy-loans", "kind": "expert", "within": "toy-org", …}
```

- **Written in the same studio, from a different opening brief.** The
  interviewer asks a policy owner what no one in the organisation may do,
  which cases must never go wrong (harm, unfairness), and which limits are
  hard. It does not ask how they judge a single case: that is the experts'
  pack.
- **Contents:** limits (`limits.json`), never-lines, and organisation cases
  (harm and fairness). No skill job of its own.
- **Signed by a role** (D9): the sign-off records the role and the person
  holding it at the time.
- **Checks:** every organisation case runs against the engine and every skill
  that declares `within: toy-org`, at 100%, like harm cases. An expert case
  that contradicts an organisation case (same input, looser answer) is red.

### 5.3 The change mode in the studio

1. The studio opens the expert's **signed** pack, read from `main` (public
   for the toy), not an empty page. *Corrected 2026-12-07: a page cannot
   fetch from GitHub; the signed pack is baked in at publishing (§4.13).*
2. The expert says what changed, in their words: *"The market is bad: I want
   30%, not 35%."* The interviewer asks why, and keeps the reason.
3. The studio shows the consequence before signing, from the cases: *"At 30%,
   2 of your cases change answer (c03, c08) and 2 no longer test your limit
   (c03, c07). Here are 2 new boundary cases: check the answers."* The expert
   answers before seeing any suggestion (spec 0004 §5.11 item 7).
4. Readiness as today, plus the within-limits check (§5.1), shown in the page.
5. The expert signs. The sign-off records the reason for the change.

### 5.4 From signature to pull request

- **First, a bench importer**, which any door will need:
  `bin/vv import --pack toy-loans --by NAME export.json` writes the files from
  a studio export (pack, cases, settings), signs them with each item's chosen
  or accepted mark, and prints what changed. Run by the consultant; pushing
  the branch stays a person's act.
- **Then, the door** (0004 W5, D2): the studio's server side runs the same
  import and opens the `studio/` pull request through the App. The studio
  then shows the result as it arrives (0004 W6): green and live, red with the
  reason in plain words, or waiting for a builder.

**The worked example, after this spec:** one pull request, opened by the
studio, containing `settings.json` (30%), the rule's new text, c03 and c08
with new answers, two new boundary cases, and the sign-off with the reason.
No builder: the engine already reads the setting. Green, merged, published;
on 2026-12-06 that part took about 25 s (§4.1).

### 5.5 When the organisation tightens

If the policy owner lowers the limit below an expert's setting, the
organisation's limit applies at once (the engine never uses a looser value).
The run names every expert pack whose setting or cases now conflict, as a task
for that expert to re-sign. Whether that pull request is red until they do,
or green with the conflicts marked, is F6.

### 5.6 Acceptance before production (X8, from F9 (e))

Added 2026-12-07 after the owner adopted F9 (e). The lab has only one stage
(0001 §1), so X8 builds a toy version of three:

- **dev**: a pull request. The checks run there, as today.
- **acceptance**: `main`. A green merge lands here, as today.
- **production**: the version named in a signed **promotion record**,
  `studio/<pack>/production.json`. It holds `version` (a commit on `main`),
  the settings in force at that version, who promoted it and when, the impact
  shown to them, the direction (tightens or loosens) and, for a loosening, the
  second signer. It is an answer-key file (`truth`) in the `studio/` lane.
  The engine serves the production settings when `VV_STAGE=production`, and
  `/health` names the stage. Rolling back means promoting the earlier version
  again.

**Impact.** `harness/acceptance/traffic.json` holds invented "recent traffic":
1,000 toy applicants, generated from a fixed seed, with ratios spread around
the limits and a few with no income. `vv impact` replays it twice: with the
production settings and with acceptance's (the working tree). It reports how
many decisions flip in each direction, with five examples of each. `vv run`
prints it, and the results page shows it. The studio page computes the same
thing from the traffic baked into it, so the expert sees it before signing a
change and again before promoting it.

**Direction.** The run decides, not the expert. A change loosens if it does
any of the things listed in F9. Promoting a loosening without a second
signer, recorded as a role, is red.

**Promotion in the studio.** The page gets a *promote* screen: what
acceptance holds against production, the impact, then a signature. It exports
a `"kind": "promotion"` bundle that `vv import` writes as `production.json`
and signs. That is one more pull request, so an expert's change reaches
production after two signatures and two green runs.

Not in X8: harm cases run on the traffic. Never-lines are tested per case
today; checking them on 1,000 explanations needs a generic version of each
never-line, which does not exist yet.

---

## 6. Work required

| # | Piece | Lane | Done when |
|---|---|---|---|
| X1 | `limits.json`, `settings.json`, `kind`/`within`/`signer_role` in the pack schema, both into `truth` and the `studio/` lane; within-limits check | harness | `vv run` red on a 40% expert setting, green on 30%, with the plain-words line. **Built 2026-12-07** (§4.10) |
| X2 | The engine reads the signed limit and setting; `engine/rules.json` removed | logic (a builder: Claude Code or Codex) | every existing case unchanged at 35%; `/health` reports the value in force. **Built 2026-12-07** (§4.12, PR #48) |
| X3 | `studio/toy-org/` signed by a role; organisation cases checked at 100%; contradiction check | studio + harness | a contradicting expert case is red with its reason. **Built and signed 2026-12-07** (§4.11) |
| X4 | `bin/vv import` | harness | a signed change from the studio becomes files and signatures in one command. **Built 2026-12-07** (§4.14; done-when revised: the importer takes the change mode's export, the format X6 defined) |
| X5 | The rehearsal: the 30% change, through X4, by the owner playing the expert | studio | one pull request, green, merged; time measured. **Done 2026-12-07** (§4.17): on the one-question page (§4.16), not the X6 page; it became 31%; #52, 87 s from signature to merge |
| X6 | Change mode in the studio page (§5.3) | the page | the owner opens the signed toy-loans pack and produces the X5 export from it. **Built 2026-12-07** (§4.13; the pack is baked in, not read live); the owner's own run is X5 |
| X8 | Acceptance before production (§5.6, F9 (e)). **X8a built 2026-12-07** (§4.18). X8a traffic and `vv impact`; X8b `production.json`, its check, the engine's production stage (a builder); X8c direction and the second signer; X8d the impact and promote screens in the studio page, and `vv import` for promotions; X8e the owner promotes the 31% | harness, logic, studio, the page | the owner sees the impact of 31% on the toy traffic in the studio, promotes it, and `/health` in the production stage reports 0.31; a loosening promoted without a second signer is red |
| X7 | The door and the results read back (0004 W3, W5, W6) | private studio repository | a signed change lands as a pull request without a terminal |

**Order revised 2026-12-07, after the owner's direction (§7.1): X1 → X3 →
X2 → X6 → X4 → X5 (in the studio, not a terminal) → X7.** **Revised again 2026-12-07: X8 before X7** (§7.1). The studio's change
mode and organisation brief come before the importer, so the rehearsal is done
the way an expert would do it.

X1–X5 are bench work in this public lab. X6 is the toy page. X7 waits for the
private studio repository (§4.7) and for §4.15 to be verified.

---

## 7. Decisions needed

| # | Question | Options | Recommendation |
|---|---|---|---|
| F1 | Where `max_ratio` lives | (a) organisation limit + optional expert setting, both signed, `studio/` lane, engine reads them; (b) keep `engine/rules.json` but add it to `truth` (signed, still the builders' file); (c) leave it | **(a)**: it is the only option where the people who answer for the number own it, and it makes a change of judgement a one-pull-request change |
| F2 | 0004 D11: may an expert be stricter than the organisation | yes / no | **yes**, only loosening is blocked; the worked example needs it |
| F3 | 0004 D9: who signs the organisation pack, and how it is recorded | a named person / a role (recorded with the person holding it) | **a role**, recorded with its holder at signing time |
| F4 | The first road from studio to pull request | (a) `vv import`, run by the consultant, now; (b) the hosted door first (0004 W5); (c) both at once | **(a) then (b)**: the importer is needed by any door, and it can be tested this week without hosting or keys |
| F5 | Identity once a door commits for the expert (D6 pinches) | (a) sign-in at the door, its verified identity recorded in the sign-off; (b) typed name plus the consultant's git identity, recorded as *submitted by* | **(b) while the consultant runs `vv import`**, said plainly in the sign-off; **(a) before any expert signs alone through the door** |
| F6 | The organisation tightens below an expert's setting | (a) the organisation's pull request is red until each expert re-signs; (b) green, the organisation's limit applies at once, conflicting expert packs are marked for re-signing | **(b)**: a tighter limit must not wait for every expert, and the engine already applies the lower value |
| F7 | Is a reason required for every change | required / optional | **required**: a change without a reason cannot be defended later (0004 §5.11 item 3) |
| F8 | Does a change to the organisation pack need two signers | yes / no | **yes for the organisation pack, no for an expert's**: one person should not move every expert's limit alone, and green merges in about 25 s |
| F9 | Which signed expert changes may go live without a second look (added 2026-12-07 after the X5 rehearsal: 87 s from signature to main, §4.17). **Revised the same day** after the owner's remark: *"the overall infra include dev, acceptance and prod harness. May be the domain expert changes can be first tested in acceptance."* The first version assumed that merged means live. That is true only in this lab, which has no acceptance or production stage (0001 §1 non-goals). | (a) every signed, green change goes straight through, as today; (b) by direction: a change that only tightens goes straight through, one that loosens or removes protection needs a second signer; (c) as (b), plus a waiting period before a loosening merges; (d) every expert change needs a second signer; (e) **every expert change goes through acceptance first**. Merged and green, it is deployed to acceptance, never straight to production. There the expert sees what it would do to recent traffic: how many decisions flip, examples of each kind, the harm cases run on that traffic. They then sign a second time, to promote it to production. A change that loosens also needs the second signer of (b) at that step. | **(e)**: the second look comes from the consequences, measured on realistic traffic, not from a second person reading files. A second person is still needed when protection is removed. *Loosens* means: raising an own setting (still within the organisation's limit), removing or rewording a never-line, removing a case, removing a harm case's `must_not_say` words, changing a harm case's expected answer, or marking an active case *waiting*. The run decides the direction, not the expert. The second signer is the policy owner or a named peer, recorded as a role (as F3). Production keeps the previous signed version, so a promotion can be rolled back. Prerequisite: F5 (a). Not measurable in this lab without a toy acceptance stage: a file of invented "recent traffic" could stand in for it |

### 7.1 Decisions taken

| # | Answer | How |
|---|---|---|
| Spec | Approved | owner, 2026-12-07: "go, all recommendations adopted" |
| F1 | (a) a signed organisation limit plus an optional signed expert setting, in the `studio/` lane; the engine reads them | owner adopted the recommendation, 2026-12-07, together with F2–F8 in one answer, not one by one |
| F2 | Yes: an expert may be stricter, never looser (answers 0004 D11) | same |
| F3 | A role, recorded with its holder at signing time (answers 0004 D9) | same |
| F4 | `vv import` first, then the hosted door | same |
| F5 | (b) typed name plus *submitted by* the consultant while `vv import` is the road; (a) a sign-in before any expert signs alone | same |
| F6 | (b) the organisation's limit applies at once; conflicting expert packs are marked for re-signing | same |
| F7 | A reason is required for every change | same |
| F8 | Two signers for the organisation pack; one for an expert's | same |
| X3 roles | The toy organisation pack is signed by the **policy owner** and the **risk officer**; the owner signs both | owner chose, 2026-12-07. One person in both roles: the run warns that F8 protects nothing yet (§4.11) |
| Direction | *"What is very important is to have the studio built around the end users. They are not technical at all (they don't know prompt engineering) but they possess the gold truth. I think we should progressively move to the Studio."* Signing from a terminal (as for X3) is a stopgap: each later piece moves a step of the loop into the studio | owner's statement, 2026-12-07 |
| Order | X1 → X3 → X2 → X6 → X4 → X5 (in the studio) → X7 | owner chose the recommendation ("go with that order"), 2026-12-07 |
| X3 signed | `toy-org` signed by the owner as policy owner and as risk officer, every item marked *accepted* (drafted by Claude); `toy-loans/pack.json` re-signed, also *accepted* (it was *chosen* before) | owner signed, 2026-12-07T09:59:56Z |
| UI style | B, one question per screen, the same for every domain pack (§4.16) | owner chose, 2026-12-07: "we want a generic UI style for any domain packs right? I like the B" |
| X5 | Rehearsed: limit 31%, reason "the market is bad. I want to be more careful", signed in the studio; c03, c11, c12 *chosen*, `pack.json` *accepted* | owner signed in the studio, 2026-12-07 11:10:50Z; merged as #52 |
| F9 | (e): every expert change goes through acceptance first; the expert sees its impact and signs again to promote it; a loosening also needs a second signer | owner, 2026-12-07: "F9 adopted" (the recommendation, after the owner proposed acceptance) |
| Order | X8 before X7 | owner, 2026-12-07: "go with X8 before X7" |

### 7.2 Decisions for X8

| # | Question | Options | Recommendation |
|---|---|---|---|
| G1 | What "production" is in the lab | (a) a signed promotion record, `studio/<pack>/production.json`, read by the engine when `VV_STAGE=production`; (b) a `production` branch, fast-forwarded on promotion; (c) a record only, with nothing serving it | **(a)**: one signed file, rolled back by promoting again, using the same lane, sign-off and import as everything else; (b) brings branch rules the lab does not have |
| G2 | Where production starts | (a) at `b772be2`, the last version before X5 (35%), so the rehearsal promotes the 31%; (b) at today's `main` (31%), with nothing to promote | **(a)**: X8e then rehearses a real promotion |
| G3 | Who the second signer is in the toy | the policy owner role / a named peer expert | **the policy owner role**, signed by the owner. The run warns, as for F8, that one person holding both signatures protects nothing yet |

---

## 8. Risks

- **R1. Fast means unreviewed.** A signed, green change is live in under a
  minute (§4.1). That is the design for an expert's own pack; F8 is the brake
  for the organisation's. F9 (open) proposes acceptance before
  production for every expert change, and a second signer when one loosens.
  Measured at 87 s from signature to main (§4.17).
- **R2. A setting hides a rule.** Not every change of judgement is a number.
  A new rule the code cannot apply still needs a builder: it goes in as
  waiting cases, as today. The studio must say which kind of change it is.
- **R3. Identity is weak until F5 (a).** A typed name proves nothing; the
  consultant's git identity proves only who submitted. Real experts signing
  alone need a sign-in.
- **R4. Keys at the door.** The App's private key in Lovable's secrets is
  0004 R5; it is not acceptable for real experts without spec 0002's baseline.
- **R5. Public toy repository.** Every signed pack here is public. Real packs
  go to private repositories only.
- **R6. The contradiction check is too blunt.** Same input, looser answer is
  easy for numbers and hard for judgement domains (shortlists). The toy
  proves the mechanism; spec 0005 findings may change the check.
