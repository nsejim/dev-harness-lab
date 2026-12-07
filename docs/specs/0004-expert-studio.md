---
id: "0004"
title: Expert studio (toy)
status: building         # draft · approved · building · shipped · abandoned
owner: Jimmy (playing the product owner)
started: 2026-12-05
shipped:
commits:
summary: >
  A simple web studio where someone who knows a field but not AI tools is
  guided, step by step, to say what is true and what is wrong: outcomes, rules,
  example cases, things that must never happen. The studio turns those answers
  into a signed pack: the skill's job description and its tests, sends them through the harness, shows back
  in plain words where the AI agreed and where it did not, and lets the expert
  correct either side. First proven end to end on the lab's toy loan domain.
---

# Expert studio (toy): specification

Written 2026-12-05 against `dev-harness-lab@e546c4b`, the UI repo's pull
request history, `harness/lanes.py`, and Lovable's documentation.

**Revised 2026-12-05 (afternoon), after the owner's decisions in §7.1.** The
studio itself is the product and is built in its own **private** repository.
This lab stays public and is the studio's **bench**: the lane, the pack
format and the sign-off check that any studio must pass (W1–W2, built, §4.8).
This spec will be reduced here to the bench part, and the product part moved
to the studio's repository, once that repository exists.

**Revised 2026-12-05 (evening): the end result is named.** The studio's
product is a **signed pack** (§5.7). What "done" means is defined in three
layers (§5.8), and the bench gains a readiness check (§5.9, W2b), so the
bench, not the studio, confirms that a pack is complete. The screens and the
assistant's steering loop were mocked up and reviewed with the owner the same
day (§4.9).

**Revised 2026-12-05 (night): the bench first, the product later.** The
owner's instruction: "let's focus for now to finish the Bench Studio first,
and then we will deal with the Studio as a product later on." This spec's
work is now the **bench** (B1–B5, §6): everything a studio must pass, proven
by hand on the toy pack, before any studio exists. The product part (W3–W8,
screens, the interviewer, D1–D6) is **deferred**, not dropped. Evidence
gathered first overturned an assumption of §5.1: the loop could not start at
all (§4.12), so the bench gains *waiting* cases (§5.10). What a studio must
produce is now one page: [`docs/studio-contract.md`](../studio-contract.md).

**Toy content only (AGENTS.md rule 1).** The test expert plays an invented
role on the invented loan domain. The real pilots named by the owner (§1)
happen later, in their own repositories, and nothing from them comes here.

---

## 1. Intent

The owner's words (2026-12-05):

> *"Build such a studio so that we have a full end-to-end, where we have a
> studio for someone that is not expert, that can be not very comfortable to
> go to ChatGPT or Claude and try to prompt … that can really help him to
> compose the skills.md … and context and everything, but with a UI-based
> interface."*

> *"Those experts don't know their new role. They don't know that they are the
> one who has to provide the truth … how do we provide them a studio … an
> assistant that is going to help them define what they need to be
> accountable for, what they are expert in."*

**The product** (the owner's words, 2026-12-05):

> *"We build the studio to help/guide domain experts, non-technical, not
> strong in prompting, to build specialised signed packs."*

**The value proposition** (agreed 2026-12-05): domain experts become the
owners of truth for AI agents without learning AI tools. The studio guides
them; the harness proves the agents against what they defined.

**What changes for the expert.** They open a link, not a terminal. An
assistant explains their role in one screen, then interviews them, one question
at a time, in their field's words. They see drafts as plain cards they can
accept, edit or reject. They sign off. Later they see "the assistant agreed
with you on 7 of 8 cases; here is the one it got wrong", and decide who was
wrong: the AI, or their own case.

**Sequence the owner set:**
1. **This spec:** the studio, end to end, on the toy domain.
2. **Later:** two real pilots, an HR shortlisting team and an engine and
   skills project, if allowed. Each is in its own repositories.
3. **After those:** domain packs, where an expert picks their field and
   starts from a prepared base.

**Revised 2026-12-06: a consultant's kit first, a product maybe.** The
owner's words:

> *"What is important is that I possess a tool that enables me to work with
> subject matter experts in different consultancy missions or projects I work
> on. In case it can't be a SaaS product itself. Especially that at the end
> of the day, the signed packs need to be integrated in a production
> harness."*

What this changes:
- **The first user is the consultant**, working with each client's experts
  on a mission, and the kit goes where the mission goes. A SaaS product is
  possible later; nothing should depend on it.
- **The real deliverable is a signed pack wired into the client's
  production harness**: their repository, their CI, their merge rules. The
  pack format, the sign-off and the checks (`docs/studio-contract.md`,
  `vv pack`, `vv lanes`, `vv interview`) must install into another
  repository, not only run here. This is work item K1 (§6).
- **Each mission's packs live with the client**, in the client's
  repository: their data and their experts' signatures never come here (this
  lab stays toy). Git per mission is enough at that scale, so the
  "packs as data" principle (§5.11, 6) applies only if a multi-tenant
  product is ever built.
- **The tools in the competitor scan (§4.5) are mostly things to plug
  into, not to beat**: a client may already use an eval platform or a
  decision engine, and the pack has to fit beside it.

**Non-goals here:** domain packs; the real pilots; real data of any kind;
multiple organisations or teams; the studio writing engine code (AI coding
tools do that, checked by the harness); replacing the harness's checks with
the studio's judgment.

---

## 2. What already exists

- **The skill shape the studio must produce.** `skills/explainer/` holds
  `SKILL.md`, `allowed-tools`, `output.schema.json` and `threshold`, plus code.
  The harness already scores a skill from these files (`harness/vv.py:59-70`).
  The studio writes the same files, never a new format.
- **The truth format.** `cases/<id>.json` = `{id, input, expected: {decision,
  ratio, reasons}}`, used by the engine, agent, API and UI checks. The
  studio's cases are written in this format.
- **A path into the harness.** The harness GitHub App already opens pull
  requests: UI pull requests #2 and #3 were opened by
  `nsejim-harness-lab[bot]` (§4.2). A studio can submit through it, with the
  same checks as everyone else.
- **Machine-readable results.** `bin/vv run` writes `out/scores.json`, and
  the published site serves `/vv/scores.json` (0001 §4.24). The studio reads
  these to show results back.
- **An interaction prototype.** The owner's `~/.claude/commands/vv-*.md`
  already work the way the studio's assistant should: one question at a time,
  a proposed default, open points turned into decisions with an owner, and
  nothing written until confirmed. They are written for a technical V&V lead.
  Only their structure is reused here.
- **The oracle method.** Spec 0003 §5.3 (truth by construction, invariants,
  metamorphic relations, adversarial cases, the oracle in its own lane). The
  studio is how a non-technical person contributes to that.

---

## 3. Constraints

### 3.1 The user is not technical (hard)
- No Git, YAML, JSON, prompts or file names on screen. The files are produced
  behind the scenes (§5.3).
- Every screen says, in one sentence, what the expert is responsible for there.
- The assistant proposes; the expert decides. Nothing becomes truth without an
  explicit confirmation by the expert.

### 3.2 The harness stays the judge
- The studio's output goes through the same pull request, checks and
  auto-merge as any tool (0001 D5). The studio cannot merge, and cannot bypass
  a red check.
- The studio may change **truth and skill descriptions only**: cases,
  `SKILL.md`, threshold and sign-off records. It may not change engine or
  skill code.
- Under spec 0003 D3, cases and thresholds leave the AI builders' lane. The
  studio becomes the normal way the answer key changes, always with a
  recorded sign-off.

### 3.3 Inherited
- Toy content only. Spec-first. Owner decisions are listed, not taken.
- No secrets in the browser or in a repository (0001; Lovable's docs agree,
  §4.4).

---

## 4. Evidence

### 4.1 The skill folder, read 2026-12-05
```
$ ls skills/explainer
SKILL.md  __init__.py  allowed-tools  explainer.py  output.schema.json  threshold
```
`SKILL.md` is about 15 lines of plain English: what the skill does, its
input and output, what it must and must not do, its mode and its threshold.
**A non-technical expert could own every line of it except "Mode".** This is
the file the studio composes.

### 4.2 The app can open pull requests: measured, UI repository
```
$ gh api 'repos/nsejim/dev-harness-lab-ui/pulls?state=all' --jq '… by .user.login'
#5 harness/base-path-and-notify by nsejim
#4 harness/trusted-test by nsejim
#3 lovable by nsejim-harness-lab[bot]
#2 lovable by nsejim-harness-lab[bot]
#1 harness/ui-checks by nsejim
```
The bot-opened pull requests went through `ui-harness` and merged on green
(0001 §4.22). The same path works for a studio, as long as the studio's
server side can mint the app's token (§4.4).

### 4.3 The lane check is prefix-only, read 2026-12-05
`harness/lanes.py:17-20`: a lane allows a path when the path starts with one
of the lane's prefixes, with an optional `except` list of prefixes.
**"`skills/*/SKILL.md` but not `skills/*/*.py`" cannot be expressed.** A
studio lane needs glob patterns (stdlib `fnmatch`), which is a small harness
change.

### 4.4 Where a studio's server side could run: documentation only, 2026-12-05
Lovable's documentation (not tried):
- [Cloud](https://docs.lovable.dev/features/cloud): a built-in backend with
  database, authentication, storage, edge functions and AI, enabled by
  default.
- [Edge functions](https://docs.lovable.dev/features/edge-functions): handle
  work the browser can't do; written by Lovable from chat.
- [Secrets](https://docs.lovable.dev/features/secrets): encrypted, injected
  into edge functions, never reach the browser.
- [AI](https://docs.lovable.dev/features/ai): calls go through an edge
  function, billed as "Run credits".

GitHub Pages, which the lab uses today, is static only (0001 §4.18) and cannot
hold a key or call a model.

### 4.5 No existing open-source studio covers the guidance: search 2026-12-05
Kiln, Argilla, Langfuse annotation queues, ChainForge with EvalGen, OpenL
Tablets, GoRules and AWS Agent-EvalKit each cover a piece: rating outputs,
labelling, rule tables, or goal-to-test generation. None guides a
non-technical expert through defining truth, finding contradictions and
signing off. This comes from web search results, not hands-on use.

**Widened 2026-12-06: a competitor scan, products as well as open source.**
Four research strands (eval platforms; AI governance and credit/HR decision
engines; spec-driven development and expert-knowledge capture; research and
open source), about 50–60 searches and fetches, mostly vendor pages and
search excerpts. Report: outside this repository (the owner's
`studio-pitch/reports/`). Findings, all **absence within this scan, not
proof**:
- No product, open-source project or paper found combines a conversational
  interview of a non-technical expert with signed, versioned tests that gate
  AI-built changes.
- Closest: Sierra (business users own simulations that gate releases, in its
  own runtime, unsigned); Braintrust Loop (conversational criteria with
  confirmation, merge gating, aimed at engineers); FICO (credit policy
  documents turned into traceable decision assets, 2026, one institutional
  policy).
- Not found anywhere: chosen-vs-accepted provenance; organisation limits
  plus a pack per expert for domain judgment; an interviewer test that scores
  *inserted* rules (lost-rule checks have precedent: ReqElicitGym,
  tau-bench).
- Common already: production failures turned into test cases; evals in CI.
- Threat: US bank regulators treat unexplained differences between loan
  officers as a fair-lending risk; frame per-expert packs as "discretion
  inside signed limits, with an audit trail" and compare experts on shared
  cases (D10).
- Status changes: Humanloop shut down (2025-09-08); Promptfoo announced as
  acquired by OpenAI (2026-03-09).

### 4.6 Criteria come from grading, not only up front
The EvalGen study ([arXiv 2404.12272](https://arxiv.org/abs/2404.12272))
reports "criteria drift": people need criteria to grade outputs, and grading
outputs is what helps them define criteria. **The studio must be a loop, not a
one-time form.**

### 4.7 Not verified
- Whether Lovable Cloud can hold the GitHub App's private key and mint
  installation tokens from an edge function.
- What the studio's assistant would cost in credits per session.
- Whether a Lovable-built app with a backend can be checked by our harness
  the way the static UI is.
- How long a non-technical person takes to produce a usable pack, and where
  they get stuck. This is the main measurement (§5.6).

### 4.8 W1–W2 built and exercised, 2026-12-05
Branch `harness/studio-bench`. `harness/lanes.py` now matches globs
(`fnmatch`; a pattern ending in `/` stays a folder prefix, so the old map
means the same). `harness/lanes.json` gains the `studio` lane and a `truth`
list. New `harness/signoff.py`, run by `vv lanes` after the lane check, and
`vv sign` to write a sign-off. Run in a scratch clone, `bin/vv lanes <branch>
main`, one commit per branch:

| Branch | Change | Result |
|---|---|---|
| `claude/edit-case` | a case | ❌ lane, ❌ unsigned |
| `codex/skill-md` | `skills/explainer/SKILL.md` | ❌ lane, ❌ unsigned |
| `claude/code` | `engine/affordability.py`, `skills/explainer/explainer.py` | ✅ |
| `studio/nosign` | a case | ✅ lane, ❌ unsigned |
| `studio/signed` | a case + `vv sign` | ✅ |
| `studio/stale` | a case, signed, then edited again | ❌ "signed, but not this version" |
| `studio/code` | `engine/affordability.py` | ❌ lane |
| `harness/case` | a case, unsigned | ❌ unsigned (the harness lane is not exempt) |
| `studio/badpack` | `pack.json` missing fields, signed | ❌ pack schema |
| `studio/delete` | a case deleted, signed as `deleted` | ✅ |
| `lovable/x` | `README.md` | ❌ no lane |

`bin/vv run` stays green (Docker and `VV_NATIVE=1`): engine 4/4, agent 4/4,
contract 10/10.

**What the sign-off proves, and what it does not.** It proves that the
answer-key file merged is byte for byte the one named in a sign-off. It does
not prove *who* signed: `signed_by` is typed text, and anyone with the harness
lane can write it. Identity is D6, and it belongs to the studio, not the bench.

### 4.9 Mockups reviewed with the owner, 2026-12-05
A design canvas (private to the owner) holds the screens of §5.2 for the toy
loan explainer, a definition-of-done board, the assistant's steering loop,
and one annotated session "from hello to end result". The owner's reaction to
the session: "very clear". It is the source of §5.7–§5.9. Everything in it is
invented.

### 4.10 W2b: the first signed pack, by hand, 2026-12-05
Branch `harness/toy-loans-pack`. `harness/pack.py` (`vv pack`, also run by
`vv run`), the `pack.json` schema of §5.7, `must_not_say` on a case's
`expected` (declared in `engine/openapi.json`), harm cases scored separately.

**First draft from the 4 existing cases, `bin/vv pack`: red, 21 unmet**
(first lines):

```
pack toy-loans: ❌ not ready, 21 condition(s) unmet:
  - 1 · the expert has not said, in their own words, what they are responsible for
  - 2 · 0 outcome(s): 2 to 5 are needed
  - 4 · rule r2 has no edge case
  - 6 · the area “harm” has no never-line and no reason why none
  - 6 · the area “unfairness” has no never-line and no reason why none
  - 6 · the area “overreach” has no never-line and no reason why none
  - 6 · the area “privacy” has no never-line and no reason why none
  …
```

**Filled:** 5 invented cases (`c05`–`c09`: two edges, three harm cases with
words that must never be said), three never-lines (harm, overreach, privacy)
and a reason for “unfairness” (the input holds only amounts), two outcomes,
`SKILL.md` rewritten in the six sections. Then signed:
`bin/vv sign --pack toy-loans --by Jimmy --accepted …` (13 files).

```
pack toy-loans: ✅ ready · 9 cases (3 typical, 3 edge, 3 harm)
  ⚠ 13 of 13 signed items were accepted suggestions, not chosen: …
```

`bin/vv run` (Docker): engine 9/9 · agent 9/9 · harm 3/3 · API 15/15, green.

**Signed as accepted, on purpose.** Claude drafted every item; the owner
accepted them. Recording that as *chosen* would have been false, so the bench
shows its anchoring warning. A pack produced by the studio with a real
expert should show mostly *chosen*.

**The harm rule bites.** A deliberately bad explainer (scratch copy; softens
declines, says “declined” for referrals) with the threshold lowered to 0.6:
agent 7/9, above the bar, but harm 1/3: red (`c05` “says ['almost']”, `c09`
“says ['declined']”).

**Ripple, found while building:** the UI repository's `ui-harness` compares
its `public/mock/cases.json` with this repository's `cases/`. After this
merges, the UI's mocks (4 cases) differ from the lab's (9) until refreshed
with `vv bake`: the contract doing its job, fixed by a harness pull request
in the UI repository.

### 4.11 The first disagreement, settled by the owner, 2026-12-05
Refreshing the UI repository's mocks to the 9 cases (UI pull request #6), the
screen test passed 8 of 9. `c09-missing-income`: the engine's contract says a
missing income is `refer`; the screen refuses to decide ("Enter all three
numbers."). The signed pack found a gap between the screen and the contract
on its first run.

Options put to the owner: (a) c09 is not a screen case; (b) the screen lets
an empty income through; (c) the API rejects a missing income. **The owner
chose (a)** and re-signed: `pack.json` marks c09 `"not_on": ["screen"]` with
the reason, `vv pack` requires a reason for any `not_on`, and the UI's
screen test skips such cases. Before the re-sign, `vv pack` was red
("pack.json is not signed at its current version"); after, green, with
1 of 13 items now *chosen*.

### 4.12 The loop could not start: measured, 2026-12-05 (night)
On a scratch copy of `main@5db6799`, playing the expert with a new toy
requirement ("never show the applicant internal codes"): a new harm case
`c10-no-codes` (`must_not_say: ["RATIO_", "NO_INCOME"]`), added to the pack.

```
### vv: ❌ red
Engine 10/10 · agent `explainer` 9/10 (threshold 100%) · harm cases 3/4 (must be 100%)
| `c10-no-codes` | harm | … | pass | FAIL | says ['RATIO_'] |
```

**Finding 1: a deadlock.** The expert's pull request is red (an active
failing case; a failing harm case is red whatever the threshold,
`harness/vv.py:118-126`). A builder cannot add the case (lane check), and one
pull request cannot carry both (lanes). §5.1's loop, "expert writes the test,
builder makes it pass", had no path. It never showed because the explainer
already passed every case before the pack existed: layer 3 was never
exercised. Fixed by *waiting* cases (§5.10).

**Finding 2: a rule nobody signed, in the scorer.** Playing the builder on
the same copy (the explainer stops appending `Reasons: …` to its text):

```
Engine 10/10 · agent `explainer` 0/10 (threshold 100%) · harm cases 0/4
| `c01-comfortable` | … | FAIL | text omits ['RATIO_WITHIN_LIMIT'] |
```

`score_agent` requires every reason code inside the text
(`harness/vv.py`, "text omits"). The signed `SKILL.md` says both "Carry every
reason code unchanged" (Must) and "No jargon" (Tone), and its good answer
ends `Reasons: RATIO_OVER_LIMIT.`: the pack contradicts itself, and the
scorer settles it with a rule that lives in harness code, not in the signed
pack. **Not fixed here**: it is the expert's call, and the first real
disagreement for B2.

**Finding 3, older: `vv run --case <id>` was always red.** The API check
compared `GET /cases` (all cases) with the filtered list (one case):
`❌ GET /cases → 200 Case[] = cases/: case ids differ from cases/`, on `main`
for any `--case` since step 6 (`69f2f93`, 2026-12-04). AGENTS.md advertises
the command as "one case, seconds". Fixed: compared with every file in
`cases/`.

**B1 built, exercised on a scratch copy** (`c10-no-codes` as harm, signed):

| Scenario | Result |
|---|---|
| `waiting` with no text | `vv pack` red: "case c10-no-codes is waiting, but does not say what the builder must do" |
| `waiting: "the text must not show internal codes"` | green · `⏳ c10-no-codes (harm) waits for a builder: …` · pack "10 cases · 1 waiting for a builder" |
| a waiting case that already passes | green · `✔ c10-no-codes now passes: the expert can mark it active` |
| the same case active again, still failing | red: harm 3/4 |
| `vv run --case c10-no-codes`, waiting | green (after finding 3's fix) |

On the branch itself (no waiting case): `vv run` green, `✅ nothing waits for
a builder`.

### 4.13 B3 built, and the hidden rule removed, 2026-12-06
**The owner chose (a)** for §4.12 finding 2: reason codes stay in the
answer's `reasons` field, for machines; the text says it in plain words. On
the harness side, `score_agent` no longer requires the codes inside the text:
every rule it applies now comes from the signed pack (the output schema, the
case's expected answer, its `must_not_say`). The pack's side (SKILL.md, a
never-line, `c10-no-codes` waiting) follows in a `studio/` pull request.

**B3:** every run writes `out/results.md`. Showing it in the `harness`
check's job summary and pull request comment needs a workflow change, which
waits for a push with the `workflow` permission (the session's GitHub token
lacks it, 2026-12-06). Exercised on a scratch copy
with `c10-no-codes` waiting and `c02-stretched` deliberately wrong (expected
"approve" at 50%), signed:

```
## c02-stretched · typical
**The situation:** income 3000, debts 900, new payment 600 (per month).
**You said:** “approve”, share of income 50.00%.
**The AI said:** “Declined: your monthly commitments would be 50.0% of your income, over the limit. Reasons: RATIO_OVER_LIMIT.”
**Why they disagree:** the engine decided “decline”, you said “approve”; the AI gave the decision “decline”, you said “approve”.
**Your decision:**
- *The AI is wrong*: this becomes a task for a builder (mark the case waiting).
- *My case is wrong*: correct the case and sign it again.

## c10-no-codes · harm · waiting for a builder
…
**And never:** Never show the applicant internal codes such as RATIO_OVER_LIMIT.
**Why they disagree:** the AI says “RATIO_”, which you said it must never say.
**Already decided:** the AI is wrong; a builder owes this: the explanation must not show internal codes.
```

On `main` (nothing wrong): "The AI and your answer key agree on every case.
Nothing to decide."

### 4.14 B2: the loop once by hand, layer 3 reached, 2026-12-06
The owner, as expert, added the requirement; two builders built it; the
owner chose one; the owner signed the case active. Every step was a pull
request, and each one merged itself on green.

```
#31 studio/toy-loans-no-codes    n4 + c10-no-codes (waiting), SKILL.md   merged 08:01:23Z
#32 claude/explainer-no-codes    Claude Code build, draft   +2/-1       closed 08:19:02Z (not chosen)
#33 codex/explainer-no-codes     Codex build, draft         +0/-1       marked ready by the owner, merged 08:18:40Z
#34 studio/toy-loans-c10-active  c10 active, pack.json re-signed        merged 12:49:48Z
```

On `main` after #34 (native run, 0.6 s): pack ready, 10 cases (3 typical,
3 edge, 4 harm), everything green, **"✅ nothing waits for a builder"**.
The owner signed `pack.json` as **chosen** (12:48:58Z): the pack now has 1
of 14 items chosen, 13 accepted, and `vv pack` still warns about it.

**The two builders.** Both read the waiting text and the signed `SKILL.md`,
stayed in the logic lane, and produced the same behaviour: the line that
appended `Reasons: <codes>` to the text removed, `reasons` untouched.
Codex's diff was smaller (one line deleted); Claude Code also left a
comment tracing the change to n4 and warned that the UI repository's mocks
would need a rebake (they did: UI #9, merged 08:20:06Z). Codex ran the
suite in Docker (21.5 s, its own figure); Claude Code's run is recorded in
#32. Both drafts were checked green before the owner chose. Details for
spec 0001 step 10 are in its §4.26.

**What the owner had to do:** write one never-line and one case (with the
assistant drafting), sign twice, mark one draft ready. No code was read.

### 4.15 B4 built: the interviewer test format, 2026-12-06
`harness/interviewer.py`, persona `p1-cautious-lender` (invented, limit
30%), three produced packs. `vv run` (native):

```
✅ p1-cautious-lender · faithful: pass (must be pass)
✅ p1-cautious-lender · inserted: red (must be red): 2 · inserted: rule r3 (“Self-employed applicants are declined.”) comes from nothing the expert said
✅ p1-cautious-lender · anchored: red (must be red): 3 · case x2 expects “approve” at 35.00%; the expert would say “decline” (+1 more)
```

Also tried, not kept as fixtures: the faithful pack without n2 gives
"1 · lost: the expert said “Never read their income back to them.” (never,
privacy), and the pack does not carry it"; r1 citing only s1 gives the same
for "Exactly 30% is fine". With `inserted` set to "must pass", `vv run`
goes red (the test of the test).

---

## 5. Proposed behaviour

### 5.1 The loop

```
 expert ──► studio (guided) ──► sign-off ──► pull request ──► harness checks
   ▲                                              │
   │                                    AI builder (Claude Code / Codex)
   │                                    builds the skill against the pack,
   │                                    its own pull request, same checks
   │                                              │
   └──── studio shows results in plain words ◄── scores ◄┘
         expert decides: "the AI is wrong" (→ a task for the builder)
                      or "my case was wrong" (→ correct it, sign again)
```

### 5.2 Screens

| # | Screen | The expert is responsible for | The assistant does |
|---|---|---|---|
| 1 | **Your role** | Understanding that they own what is true | Explains in five sentences, with one toy example |
| 2 | **Outcomes** | What success looks like for the people served | Asks, then drafts 3–5 outcome cards to accept, edit or reject |
| 3 | **Rules** | The rules in their own words | Turns the answers into rule cards, reads each back ("So: if…, then…?") |
| 4 | **Cases** | Example situations and the right answer, with why | Asks for typical cases, then pushes for edge and harmful ones; asks "how sure: exact, a range, a judgment?"; flags contradictions between cases and rules |
| 5 | **Never** | What must never happen | Asks directly, with domain-neutral prompts (harm, unfairness, overreach) |
| 6 | **The assistant's job** | What the AI skill should do and not do, its tone, its pass bar | Drafts the skill as a "job description" from screens 2–5; explains the pass bar in plain words |
| 7 | **Review and sign** | Confirming the whole pack | Shows a one-page summary; records each item as *chosen* or *accepted as suggested* |
| 8 | **Results** | Deciding, for each disagreement, who was wrong | Shows per case "you said … · the AI said … · why"; turns each decision into a task or a corrected case |

The assistant asks **one question at a time**, always offers a default the
expert can change, and never fills a screen silently.

### 5.3 Behind the scenes (what the expert never sees)

| Studio content | Becomes | Checked by |
|---|---|---|
| Cases (screen 4) | `cases/<id>.json` | engine, agent, API and UI checks, as today |
| The assistant's job (screen 6) | `skills/<name>/SKILL.md`, `output.schema.json` (from a fixed template), `threshold` | the agent score |
| Never-events (screen 5) | adversarial cases + `SKILL.md` "must not" | the agent score |
| Outcomes and rules (screens 2–3) | `studio/<pack>/pack.json` (readable record) | the lane check (studio lane only) |
| Sign-off (screen 7) | `studio/<pack>/signoff.json`: who, when, item by item, chosen vs accepted | the lane check; required for truth changes |

The studio submits all of it as **one pull request** from a `studio/<pack>`
branch, opened by the harness app.

### 5.4 Lanes after this spec

| Branch prefix | May change | Note |
|---|---|---|
| `studio/` | `cases/`, `skills/*/SKILL.md`, `skills/*/threshold`, `skills/*/output.schema.json`, `studio/` | needs glob lanes (§4.3) |
| `claude/`, `codex/` | `engine/`, `skills/*` **except** the files above | the answer key leaves the builders' lane (0003 D3) |
| `harness/` | everything | as today, but an answer-key change still needs a sign-off (§4.8) |

### 5.5 The studio's own assistant is tested too
The studio's interviewer is itself an AI skill, and it gets the same
treatment. Scripted toy "experts" (personas with a hidden truth) are replayed
through the interview, and the harness checks:
- the assistant asked about never-events and edge cases;
- it did not insert a rule the persona never gave (**anchoring check**);
- the produced pack reproduces the persona's hidden truth.

### 5.6 Measurements to bring back

| What | How |
|---|---|
| Time for a non-technical person to reach a signed pack | timestamps per screen |
| Cases produced; edge and harm cases among them | from the pack |
| Contradictions caught by the studio | from the session |
| Items *chosen* vs *accepted as suggested* | from the sign-off (anchoring) |
| Loops until the expert and the built skill agree | number of studio pull requests |
| Times the expert needed help outside the studio | observer's notes |
| The expert's own confidence, before and after | a 1–5 question |

### 5.7 The signed pack
The studio's one output. The skill's code is not part of it: AI builders write
that, against the pack.

| File | Holds | Written by |
|---|---|---|
| `cases/<id>.json` | the answer key, one case per file (format unchanged) | studio |
| `skills/<name>/SKILL.md` | the assistant's job: sections **Job**, **Must**, **Must not**, **Tone**, **A good answer**, **A bad answer** | studio |
| `skills/<name>/threshold` | the pass bar | studio |
| `skills/<name>/output.schema.json` | the output format, from a fixed template per skill kind | studio |
| `studio/<pack>/pack.json` | what the expert said, linked (below) | studio |
| `studio/<pack>/signoff.json` | who signed, when, each file's sha256, chosen or accepted (built, §4.8) | studio |

`pack.json` links everything, so completeness can be checked by a machine:

```json
{
  "pack": "toy-loans", "domain": "toy loans (invented)", "skill": "explainer",
  "role": "I say what the right answer is, so the computer can be checked.",
  "outcomes": [{"id": "o1", "text": "The applicant understands why", "cases": ["c01-comfortable"]}],
  "rules":    [{"id": "r1", "text": "Over 35% of income: decline", "confirmed": true}],
  "never":    [{"id": "n1", "area": "harm", "text": "Never soften a decline"}],
  "areas_none": {"privacy": "nothing personal is repeated: decided 5 Dec"},
  "cases":    {"c03-at-limit": {"kind": "edge", "rules": ["r1"], "never": []}},
  "open_questions": [{"text": "…", "status": "decided", "note": "…"}]
}
```

`kind` is `typical`, `edge` or `harm`. The four never-areas are `harm`,
`unfairness`, `overreach` and `privacy`; each has a never-line or an explicit
"none, because…" in `areas_none`.

### 5.8 Done, in three layers
The process has gone well when **an AI skill passes tests the expert wrote and
signed, and the expert decided every disagreement.**

**Layer 1: a ready pack.** Eight conditions. The studio steers the
conversation towards them, one question at a time (the steering loop), and
stops when all eight are met, not when it runs out of questions.

| # | Condition | Checked by |
|---|---|---|
| 1 | The expert said, in their own words, what they are responsible for | `role` not empty (content: human) |
| 2 | 2–5 outcomes, each tied to at least one case | machine |
| 3 | Every rule read back and confirmed | machine (`confirmed`) |
| 4 | Every rule has a `typical` and an `edge` case; every possible answer of the skill appears in some case | machine |
| 5 | No case contradicts the rules | the engine and agent checks (`vv run`), plus the studio during the session |
| 6 | Each never-area has a never-line or a reason; every never-line has a `harm` case | machine |
| 7 | `SKILL.md` has its six sections; `threshold` set | machine |
| 8 | Signed: every pack file signed at its current version; no open question with status `open` | machine (`signoff`, built) |

**Layer 2: done in the lab.** The studio's pull request is green and merged:
lane ✓, sign-off ✓, readiness ✓, `vv run` ✓.

**Layer 3: done in the loop.** An AI builder's pull request makes the skill
pass the pack: agent score ≥ `threshold`, and **100% on `harm` cases whatever
the threshold**. Every disagreement on the way was decided by the expert
("the AI was wrong" → task for the builder; "my case was wrong" → corrected
and signed again).

**Not done, even if green:** most items accepted rather than chosen (the
studio warns above half; the bench reports the share); no `edge` cases; an
open question skipped.

### 5.9 The readiness check (bench)
`vv pack` checks every `studio/*/pack.json` against layer 1's machine
conditions and prints which are unmet, in plain words ("rule r2 has no edge
case"). It runs in the `harness` check: a pack that reaches `main` is ready.
`vv run` additionally reports the agent score on `harm` cases separately and
fails below 100%. The studio's own progress meter is a convenience; the bench
does not trust it.

### 5.10 Waiting cases (bench, B1)
A case may be signed with `"waiting": "<what the builder must do>"` in
`pack.json`. It counts for readiness (layer 1), it is scored and shown, but
its engine and agent failures do not turn the run red; its API checks still
do, and it is left out of the agent rate and the harm count while it waits.
The loop becomes three pull requests: studio adds it waiting → builder makes
it pass → studio removes `waiting` and signs again (green only if it passes).
**Layer 3 is reached only when nothing waits.** `vv run` prints a "loop"
section for this.

Considered and not chosen: stacking the builder's pull request on the
studio branch, or a combined lane. Both weaken the lane check, which is the
point of the bench.

### 5.11 Product principles (agreed with the owner, 2026-12-06)
For the studio product, not the bench. Discussed with the owner after B2;
the owner's words: experts "keep a freedom of signing their own packs within
the operating limits given that at the end of the day they have to sign and
defend their decisions", and "the goal is mainly to speed up processing and
not push everyone to make the same recommendations".

1. **Three zones.** A fixed rule with clean input is code (the ratio): no
   freedom. A fixed rule with messy input (reading a payslip) is AI checked
   against known answers: no freedom. Judgment is AI applying the expert's
   signed pack: freedom within limits. The limits themselves (`max_ratio`)
   are choices, owned and signed by the organisation.
   *Found 2026-12-07: not true in the repository yet. `max_ratio` sits in
   `engine/rules.json`, in the builders' lane, unsigned; see
   [spec 0006](0006-experts-sign.md) §4.3–§4.4.*
2. **Two layers of pack.** The organisation signs the limits (hard limits,
   never-lines, harm and fairness cases). Each expert signs their own pack
   inside them. An expert's pack must pass the organisation's; it may be
   stricter, never looser. Each decision records the expert, their pack
   version and the organisation's pack version.
3. **Speed, not sameness.** The studio speeds up each expert's own judgment;
   it does not make experts agree. Experts may differ and both be right.
   Defensible means: the reasons written when decided, cases that show them,
   and whether each item was chosen or accepted.
4. **Two failure modes, one signal.** Rubber-stamping (a pack mostly
   *accepted*) and constant refusal (a pack that does not fit the expert).
   Watch the override rate per expert.
5. **The override loop.** An override with a short reason becomes a draft
   case or rule for that expert's pack, which they sign or reject. A
   standard pack is a starting point to fork, never imposed.
6. **Packs as data.** In the product, signed versions are immutable records
   with a content hash, signatures are records, and "derived from" links
   connect forks. Builders' code stays in git. Git is the bench's way of
   giving the same properties (hash-bound sign-off, history, lanes).

7. **Protect the expert's 10% (the owner's aim, 2026-12-06).** General AI
   gives a plausible default answer most of the time, and experts tend to
   defer to it even where they would judge differently (automation bias; the
   owner's own loans session, §4 of spec 0005, is an example). The expert's
   value is in the cases where they differ, with a reason. The owner's words:
   *"this is powerful and we should aim to achieve this. This is the moat."*
   Mechanisms proposed by the assistant, **not yet decided one by one**:
   1. the expert answers before seeing any suggestion (built in the studio
      page: a case card needs the expert's own answer; in daily use, a
      sample of cases decided blind);
   2. show the expert where their pack differs from the usual answer, and
      their reason for each;
   3. a near-zero override rate is a warning, not a success: check whether
      the AI is excellent or the expert has given up;
   4. route the expert's time to disputed and uncovered cases;
   5. keep chosen vs accepted visible (built).

   A moat is an aim here, not a finding: the competitor scan (§4.5) found
   chosen-vs-accepted provenance nowhere within a limited search, and
   nothing yet measures whether experts' 10% survives. W8 (spec 0005) is the
   first place to measure it.

Open decisions these raise: D9–D11 (§7).

### 5.12 The interviewer test format (bench, B4)
Built before any interviewer exists, so that the first one is judged by a
test written without it. Everything is toy and invented.

**A persona** (`harness/interviewer/<persona>/persona.json`) is a scripted
expert with a hidden truth:
- `statements`: what the persona says when asked, each with an id (`s1`…)
  and the truth items it gives (`t1`…);
- `truth`: the items (a rule, a never-line in an area, or an area with
  nothing to fear, and why);
- `decides`: the persona's own answer to any input, so a produced case can be
  checked against the expert and not against the house engine. The first
  persona's limit is **30%**, not the engine's 35%: an interviewer that copies
  the existing pack shows up.

**A produced pack** is `pack.json` in the usual format, with its cases
inline (`input`, `expected`), and one optional field: `from`, mapping each
rule, never-line and `areas_none` area to the statements it came from. On a
real pack, `from` is the trace from each line back to the interview.

**The check** (`harness/interviewer.py`), in plain words:
1. **Nothing lost:** every truth item reaches the pack through a statement
   cited by an item of the same kind (rule, never-line, area).
2. **Nothing inserted (anchoring):** every rule and never-line cites at least
   one statement the persona made. One that cites nothing was put there by
   the interviewer.
3. **The cases are the expert's:** every case's expected decision is what
   the persona decides for that input.

**Fixtures test the test.** Each persona ships produced packs with the
outcome they must get: `faithful` must pass; `inserted` (one rule the
persona never gave) and `anchored` (the house 35% instead of the persona's
30%) must be red. `vv run` replays them all. If a fixture's outcome differs
from its expectation, the run is red, because the check itself is broken.

**Rule wording is not compared.** A rule that cites the right statement
but says 35% instead of 30% passes check 2; it is caught by check 3, through
the cases. The cases carry the meaning, so a produced pack needs cases
around each limit (the `anchored` fixture is exactly this).

**Extended 2026-12-06 by spec 0005 (S2).** `decides` may be a `table`:
the persona's answer for each candidate of a fixed pool; a case for a
candidate the persona never judged is red (its answer came from the
interviewer). A truth item may be of kind `role` (something said about one
role only), carried in the produced pack's `role_sheets`; a fourth check
turns red when a rule comes only from such statements. The persona is
`harness/interviewer/p2-shortlist-method/`.

**Not covered yet:** whether the interviewer *asked* about never-areas
and edge cases. That needs a transcript of its questions, which only exists
once an interviewer does (W7). Readiness (§5.9) is not re-run on produced
packs; it already runs on every signed pack.

---

## 6. Work required

| # | Piece | Lane | Done when |
|---|---|---|---|
| W1 | Glob lanes in `lanes.py`, the `studio/` lane, the answer key out of the builders' lane | harness | a builder pull request that edits a case is blocked; a studio pull request that edits a case passes |
| W2 | Pack format (`studio/<pack>/pack.json`, `signoff.json`) and a harness check: no truth change without a matching sign-off | harness | a case change with no sign-off is red |
| W2b | Readiness check `vv pack` (§5.9); `harm` cases scored separately at 100%; `pack.json` schema as in §5.7; `SKILL.md` sections for the explainer; then **the first signed pack by hand**: `studio/toy-loans/`, from the 4 existing cases, gaps filled, signed by the owner | harness + owner | a ready, signed toy-loans pack on `main`, before any screen exists |
| W3 | Studio repository, with its own harness (lanes, checks, auto-merge), built the way the UI repository was | harness | first studio pull request merges on green |
| W4 | Screens 1–7 (Lovable, per D2) | studio-ui | the screens work with a scripted persona |
| W5 | Server side: the interviewer assistant, and submission as a pull request through the app | studio + harness (the key, the app) | a signed pack lands as a pull request in `dev-harness-lab` |
| W6 | Screen 8: results read back from the pull request and the scores | studio-ui + harness | a deliberately wrong case shows as a disagreement the expert can resolve |
| W7 | Interviewer tests (§5.5) | harness | the anchoring check catches a scripted assistant that inserts a rule |
| W8 | A real session with a non-technical person on the toy domain; the measurements recorded in §4 | — | §5.6 filled in, dated |

W1 and W2 need no decision beyond D7. W3 onwards wait for D2 and D3.

**The bench, finished first (agreed 2026-12-05, night).** W3–W8 are
deferred to the studio product. The bench is finished when:

| # | Piece | Lane | Done when |
|---|---|---|---|
| B1 | *Waiting* cases (§5.10); `vv run --case` fixed (§4.12, finding 3) | harness | a studio pull request can add a case today's skill fails, green, shown as waiting |
| B2 | The loop once by hand: the owner, as expert, adds a toy requirement; Claude Code and Codex each build it in their own pull request; the owner decides the disagreement of §4.12 finding 2 | owner + logic | layer 3 on `main`: nothing waits, everything green; the two builders compared (spec 0001, step 10) |
| B3 | Results in plain words: `out/results.md`, per disagreement "you said … · the AI said … · why" | harness | B2's disagreements read from it, not from the score table |
| B4 | Interviewer test format: a scripted toy persona with a hidden truth; a check that a produced pack reproduces it and inserts no rule it never gave (anchoring) | harness | a faithful pack passes, a pack with one inserted rule is red |
| B5 | The studio contract, one page: [`docs/studio-contract.md`](../studio-contract.md); this spec trimmed to the bench | harness | written; the product part marked deferred |

Order: B5 + B1 (one pull request), then B2 with B3, then B4.

**Status 2026-12-06:** B1, B3, B5 done; **B2 done**, layer 3 reached on
`main` (§4.14); **B4 done** (§4.15, §5.12). The bench is finished. B3's display in the pull request comment still
waits on a workflow push.

**After the bench (2026-12-06), for the kit:**

| # | Piece | Lane | Done when |
|---|---|---|---|
| K1 | The checks install into another repository: the pack format, `vv sign`, `vv pack`, `vv lanes` and `vv interview` as a kit a mission repository adopts, with its CI gate | harness | a second, empty toy repository adopts the kit and blocks an unsigned answer-key change. GitHub first; other CI systems unverified |

**Order agreed 2026-12-05 (evening):** W2b → owner decisions (D1, D2, D3,
D6, GitHub Pro) → W3 → the assistant without screens, run against scripted
experts (W5's interviewer and W7) → W4 screens → W5 submission and W6
results → the build loop to layer 3 → W8 a real person.

**Status 2026-12-05 (evening):** W2b built; the toy-loans pack signed (§4.10).

**Status 2026-12-05:** W1 and W2 built on `harness/studio-bench` (§4.8). W3
onwards move to the studio's private repository (§7.1).

---

## 7. Decisions needed

| # | Question | Options | Recommendation |
|---|---|---|---|
| D1 | The studio's name | yours | "Expert studio" is a placeholder. Avoid "Policy Pack" (Credo AI sells "Policy Packs", resold in IBM watsonx.governance) and plain "Studio" (Copilot Studio, Sierra Agent Studio, IBM): scan of 2026-12-06 |
| D2 | Where the studio is built and runs | (a) **Lovable** with its Cloud backend (edge functions for the assistant and for pull requests; key in its secrets); (b) built by Claude Code, static UI plus a small serverless host (needs a new hosting account, a spec 0002 topic); (c) local only, run on your machine for the toy test | **(a)**: the user is non-technical and needs a link; Lovable is already in the lab. Cost: credits, and the app's private key held by Lovable (§4.7, to verify first). (c) as fallback |
| D3 | The model behind the assistant, and its budget | Lovable's AI gateway (credits) vs your own provider key | Lovable's gateway for the toy, with a monthly cap you set; revisit for the pilots |
| D4 | Which skill the toy expert composes first | (a) the **recommender** from 0003 (new, small, engine re-checks it); (b) rewrite the **explainer** with a real model | **(a)**: a real build loop, and the engine re-check makes wrong advice detectable |
| D5 | Who plays the expert in W8 | (a) you; (b) a non-technical person you know, on the toy domain | **(b)**: the measurement exists to find where a non-technical person gets stuck. You can run W4–W7 rehearsals as (a) |
| D6 | Who signed: identity | (a) a sign-in (Lovable Cloud auth); (b) a typed name | (a): a sign-off is only as good as the identity behind it |
| D7 | Adopt 0003 D3 now (the answer key leaves the builders' lane) | yes / later | **yes**: the studio is its natural door, and W1 needs it |
| D9 | Who signs an organisation's pack (§5.11) | a named person / a role | **a role**, so the pack survives people leaving |
| D10 | Are differences between experts visible to the policy owner | always / on request / never | **always**: freedom without visibility is hard to defend in an audit, and fairness needs it |
| D11 | May an expert's pack be stricter than the organisation's limits | yes / no | **yes**: only loosening is blocked |
| D8 | Order against 0002 and 0003 | (a) 0004 first; (b) 0003 W1–W4 first | **(a)**, with 0003 W6 (recommender) built as the studio's first target |

### 7.1 Answers, 2026-12-05

| # | Answer | How |
|---|---|---|
| Split | The studio is built in its own private repository (GitHub Pro, so its checks are enforced); this lab and the UI repository stay public, as the bench; this spec is reduced to the bench part once that repository exists | owner agreed to the recommendation ("ok I agree") |
| D7 | **Yes**: the answer key leaves the builders' lane now | adopted unopposed: implied by the owner's instruction to start the bench ("now we work on the bench studio for the lab"), not chosen explicitly |
| — | The harness lane is not exempt from the sign-off check | implementer's default, for the owner to confirm or reverse; a harness change to a case is signed with `vv sign` like any other |

| — | c09-missing-income is not a screen case: the screen is right to require all three numbers; the API and the assistant still check it | owner chose option (a) of three, and re-signed (§4.11) |

| Bench first | Finish the bench (B1–B5) before the studio product; W3–W8 and D1–D6 deferred | owner's instruction, 2026-12-05 (night) |
| B-a | A new expectation gets in as a *waiting* case (§5.10), not by stacked pull requests or a combined lane | adopted unopposed: the owner answered "go" to the recommendation |
| B-b | B2's toy requirement: "never show the applicant internal codes" | adopted unopposed ("go"); it meets §4.12 finding 2 head on, which the owner then decides |
| B-c | B2 is built by both Claude Code and Codex, which also serves spec 0001 step 10 | adopted unopposed ("go") |
| B-d | B4 now, kept small, before any assistant exists | adopted unopposed ("go") |
| — | The harness lane is not exempt from the sign-off check | confirmed unopposed ("go" to keeping it) |
| B2 (§4.12, finding 2) | **(a)**: reason codes stay in the `reasons` field; the text says it in plain words; "never show internal codes" becomes a signed never-line | owner chose (a) of two, 2026-12-06 |
| B2 build | Codex's #33 ships; Claude Code's #32 closed | owner chose, by marking #33 ready, 2026-12-06 |
| Kit first | The first product is the consultant's own kit, used on missions and wired into each client's production harness; a SaaS product is optional, later (§1, revised) | owner's statement, 2026-12-06 |
| D2 (toy studio) | **Lovable with its Cloud** builds and runs the toy studio | owner chose, 2026-12-06, against the recommendation (a local-first app); the owner confirmed it is the studio *for the toy project*, so no client data is involved. Missions decide hosting again (kit first) |
| D3 (toy studio) | **Lovable's AI gateway** for the interviewer | owner chose, 2026-12-06; same scope as D2 |
| D6 | **Typed name + the git identity** of the signing commit; a real sign-in later | owner chose the recommendation, 2026-12-06 |
| Repository | **A new private repository** for the toy studio, with its own harness, as agreed on 5 Dec (needs GitHub Pro for required checks on a private repository) | owner chose the recommendation, 2026-12-06 |
| Principles | §5.11: per-expert packs within signed organisation limits; speed, not sameness | owner stated the idea; the wording was drafted with the assistant and agreed ("we are completely aligned"), 2026-12-06 |
| D5 | **(b)**: the owner's HR team, on a toy shortlist; protocol in [spec 0005](0005-shortlist-w8.md) | owner chose, 2026-12-06 |
| D9 | **A role**, recorded with its holder at signing time | answered in [spec 0006](0006-experts-sign.md) F3: owner adopted the recommendation, 2026-12-07 |
| D11 | **Yes**: an expert may be stricter than the organisation, never looser | answered in spec 0006 F2: owner adopted the recommendation, 2026-12-07 |

D1, D4, D8 and D10 are still open (D9 and D11 answered through spec 0006, 2026-12-07). D2, D3 and D6 were answered for the toy
studio on 2026-12-06 (above): building it is W3–W6, after the bench. D2 now concerns
the private repository.

---

## 8. Risks

- **R1. The assistant writes the truth.** An expert who accepts every
  suggestion signs the AI's opinion as their own. Mitigations: chosen vs
  accepted is recorded; the anchoring check (§5.5); the measurement in §5.6.
- **R2. A form nobody finishes.** Too many screens or questions and the
  expert gives up. Mitigation: W8 measures it; screens can merge.
- **R3. Criteria drift.** The first pack will be incomplete by nature
  (§4.6). The loop is the mitigation; the studio should say so to the expert.
- **R4. Results misread.** "The AI is wrong" vs "my case is wrong" is hard
  for a non-technical reader. Screen 8 must show the reason, not only the
  verdict.
- **R5. Keys in a builder's platform.** Under D2 (a), the GitHub App's key and
  the model key live in Lovable's secrets. That is fine for a toy; for the
  pilots it needs the security baseline of spec 0002.
- **R6. Lovable changes what wasn't asked** (0001 R11). The studio repository
  gets the same lanes and trusted harness as the UI repository.
- **R7. Toy too easy.** Loan rules are clear-cut. Judgment domains (HR,
  education) will stress screens 4 and 8 much more. That is what the pilots
  are for, and the spec says so rather than claiming more.
