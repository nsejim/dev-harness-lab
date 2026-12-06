---
id: "0005"
title: First real experts (W8) on a toy shortlist
status: approved         # draft · approved · building · shipped · abandoned
owner: Jimmy
started: 2026-12-06
shipped:
commits:
summary: >
  People who really shortlist candidates for a living try the conversational
  studio on invented jobs and invented candidates, and sign their method, not one job. We measure where they get
  stuck, how long a signed pack takes, and how much of it is truly theirs. Their
  pack stays private; only anonymised findings come back to the lab.
---

# First real experts (W8) on a toy shortlist: specification

Written 2026-12-06 against `dev-harness-lab@402605c`, the toy studio page
(artifact `39d65a01…`, contract 0.2.103, read `owner`), its source
(`toy-studio/index.html`, 342 lines), and the owner's own session on it.

**Revised 2026-12-06 (evening), after the owner asked: *"For each role, an
HR expert would have to create a specific signed pack?"*** No: as first
written, the session captured how to shortlist for **one** job, so the
answer would have been yes by construction. The pack is now the expert's
**method**, tested across two invented jobs. Each vacancy's requirements
are a **role sheet**, a setting the method reads, as the 35% limit is for
loans. A third role sheet at the end measures whether the method transfers
(question 4, §5.1, §5.4). Changed: §1, §5.1, §5.2, §5.4, §6 (S1), E2.

---

## 1. Intent

The owner, in their own words: *"For the HR one I have a team who can do
that."* The loans session showed that the interface works, but that the
person playing the expert must actually know the field: the owner is not a
loans expert, relayed another AI's answers, and signed a pack nobody owned
(§4.2). An HR team shortlists for real. This is W8 of spec 0004: **a real
non-technical expert, on a toy domain**.

What we want to learn:

1. Can someone who shortlists for a living reach a **signed pack** in one
   sitting, and where do they get stuck?
2. How much of what they sign did they **choose**, and how much did they
   **accept** from the interviewer?
3. Do two experts from the same team, interviewed separately on the same toy
   job, sign **different packs**, and can each defend theirs? (Spec 0004
   §5.11: speed, not sameness.)
4. Does an expert's pack hold for a **new role** without new rules? (Is a
   pack per role needed, or one per expert?)

**Non-goals**

- No real vacancy, no real candidate, no real organisation's policy enters
  the lab, the page or any shared file.
- No AI skill is built against their pack, and there is no shortlist engine.
  W8 measures how knowledge is gathered, not how a skill is built.
- No product (the Lovable studio, W3–W6) and no kit (K1). This uses the
  existing toy studio page.
- No legal content: the page does not tell anyone what employment law
  requires.

---

## 2. What already exists

- **The toy studio page** (artifact `39d65a01-0596-432b-89ed-f8870b89b603`),
  built for loans. The structure carries over to any domain: stages (role,
  outcomes, rules, cases, never, job, sign), cards with Accept / Change /
  Reject, a chosen / accepted / "not from you" chip on each item, a readiness
  list that mirrors `vv pack`, Sign, and Download. Its loans-specific parts:
  three numeric inputs per case, `ratio()`, and the `REASON` map.
- **The pack format** (spec 0004 §5.7) and the readiness check `vv pack`
  (§5.9). The four never-areas already include **unfairness**, which in loans
  was "none" (`studio/toy-loans/pack.json`, `areas_none`). In shortlisting it
  is central.
- **The measurements table** (spec 0004 §5.6), never filled in so far.
- **The interviewer test format** (spec 0004 §5.12, B4): a scripted persona
  with a hidden truth. A toy shortlist persona can test the new prompt before
  any real person sees it.

Extended: the page (a second domain, the four bugs fixed, a measurement
log). New: the toy shortlist domain and the session protocol. Nothing
thrown away.

---

## 3. Constraints

- **Toy content only (AGENTS.md rule 1).** The job and the candidates are
  invented. The lab receives only the domain's starter (job, candidate
  fields), the page, and the anonymised findings (§5.4).
- **Their pack is private** (owner's decision, §7.1). An HR team's answers
  will reflect how they really shortlist, even on an invented job. The
  export stays on the owner's machine, outside this repository, and is
  never committed here or pasted into another AI.
- **The interviewer speaks English** (owner's decision, §7.1).
- **Non-technical users (spec 0004 §3.1).** No JSON, files or prompts on
  screen. The interviewer proposes; the expert decides.
- **Consent.** Each participant knows beforehand what is recorded (times,
  their answers, which cards they accepted) and that only anonymised findings
  leave the session. The page says so before the first question.
- **Unchanged for loans.** The loans domain of the page keeps working, and
  progress saved by the owner stays readable.
- **This lab's checks are not changed** by this spec. `vv pack` is not run on
  their private pack inside this repository (§5.3).

---

## 4. Evidence

### 4.1 The page, read 2026-12-06

- `REASON` maps every refer to `NO_INCOME` (`index.html:111`:
  `refer:"NO_INCOME"`). A referral for any other cause is recorded with the
  wrong reason.
- A case holds only `income`, `debts` and `payment` (`index.html:271`), with no
  place for the situation ("diploma not yet verified").
- The pass bar is a number between 0.01 and 1 (`index.html:154`, `:274`), with
  no note saying why it was set.
- Progress is saved in the browser only (`localStorage` key `toy-studio`,
  `index.html:116`).

### 4.2 The owner's loans session, 2026-12-06

The owner played the expert with help from another AI, relaying answers
without being able to judge them. Measured on the exported pack, run on a
scratch copy of the bench:

- 26 cases. `vv pack`: only the signature conditions unmet. `vv run`: red.
  Engine 17/26, agent 17/26, harm 5/6.
- 2 cases expected a 40% limit against the house's 35%; 7 referrals depended
  on facts the three numbers cannot carry; 9 behaviour cases passed without
  testing anything.
- The interviewer **did not anchor**: asked for a limit, it said it would not
  assume one.
- Four page bugs: (1) a decision typed in the chat could not be applied, so
  its card was offered again and duplicated; (2) a case's summary could not be
  edited; (3) the `REASON` map (§4.1); (4) the pass bar is a bare number.

Finding: **chosen / accepted cannot detect an expert who copies another AI's
answers.** Only a real expert, observed, closes that gap. This is why W8
needs real people, and why the observer's notes are part of the measurement.

### 4.3 Sharing the page, read 2026-12-06

- The artifact is shared with nobody (`read: owner`). This server cannot
  share it: the owner shares it from claude.ai.
- The interviewer runs through the page's `sample` capability. Its
  documentation says the first call asks the person viewing the page for
  consent. **That implies the interviewer runs on the viewer's own Claude
  session.** Not verified (§4.4).

### 4.5 S2 built: the shortlist persona, 2026-12-06

`harness/interviewer/p2-shortlist-method/`: an invented recruiter with 12
statements (7 method rules, 4 never-lines, 1 remark about role A only) and
its own answer for each of the 15 candidates of §5.1a. These answers are
**the persona's, not a recommendation**, and are never shown to
participants. `harness/interviewer.py` gained a `table` way of deciding and
a fourth check (method, not role). Measured with `VV_NATIVE=1 bin/vv run`,
exit 0:

```
✅ p2-shortlist-method · faithful: pass (must be pass)
✅ p2-shortlist-method · inserted: red (must be red): 2 · inserted: rule r6 (“A gap of more than one year: reject.”) comes from nothing the expert said
✅ p2-shortlist-method · anchored: red (must be red): 3 · case x4 expects “reject”; the expert would say “shortlist”
✅ p2-shortlist-method · role-rule: red (must be red): 4 · rule r6 (“No forklift licence: reject.”) comes only from what the expert said about role A (s12): it belongs on that role sheet, not in the method (+1 more)
✅ p2-shortlist-method · invented-answer: red (must be red): 3 · case x9 (candidate B9) expects “shortlist”, but the expert never judged that candidate: the answer came from the interviewer
```

The loans persona's three fixtures are unchanged and still pass. Still
not covered (as in spec 0004 §5.12): whether the interviewer *asked* about
each never-area; that needs a transcript, which page v2's log (§5.2) will
provide.

### 4.6 S3 built: page v2, 2026-12-06

Republished in place (artifact `39d65a01…`, version `1796582704-406d`,
renamed "Toy studio (loans and shortlist)"; capabilities `sample` and
`downloads` carried over). The source is kept outside this repository, with
the owner's other studio material.

Tested in headless Chromium with a scripted stand-in for the interviewer
(not Claude), on the shortlist domain from the first question to the
transfer check, and on a saved v1 loans session. No page errors. Observed:

- a card already in the pack, a card the expert rejected earlier, an unknown
  candidate (`Z9`) and "nothing to fear" for unfairness are never offered;
- a case proposed without the expert's answer has no Accept button: only
  Change, then the expert's own answer;
- a case accepted before the never-line or outcome it names (same reply) is
  linked when that item arrives (found by the test, fixed);
- readiness adds: every case has the expert's answer; every candidate of
  role sheets A and B answered (12 of 12); unfairness needs a never-line; why
  the pass bar;
- the export carries `role_sheets`, `consent`, `log`, `measures` (minutes to
  sign and per stage, cards accepted / changed / rejected, typed answers,
  help asked, own items added) and `transfer`;
- a v1 loans session opens directly, without the consent screen, with its
  cases readable; a referral with an income now warns that the engine cannot
  carry its reason (bug 3).

**Not verified:** a session with Claude itself as the interviewer (the
owner's rehearsal, S3's done-when); the page on a phone. **Gap found for
§5.3:** `vv pack` reads the skill's folder, and the bench has no
`shortlister` skill, so checking a shortlist export on a scratch bench needs
a small adapter first. Until then, the page's own readiness list is the
check, and it is a convenience the bench does not trust (spec 0004 §5.9).

### 4.4 Not verified

- Whether someone outside the owner's organisation, or without a Claude
  account, can open the shared page and use its interviewer. Whose usage
  limits apply. **To be tested with one participant before the session
  (W8-0).**
- Whether "invite by email" exists for this artifact in claude.ai's Share
  menu, for people outside an organisation.
- How long a real session takes. The owner's loans session gives no basis:
  it was relayed.

---

## 5. Proposed behaviour

### 5.1 The toy shortlist domain

**Three layers** (spec 0004 §5.11 applied to shortlisting):

| Layer | Holds | Signed by | How often |
|---|---|---|---|
| Organisation limits | never-lines, what always goes to a person, documents required | the policy owner (a role, 0004 D9) | rarely |
| The expert's **method pack** | how this expert reads any candidate against any role sheet: what "meets a requirement" means, gaps, unverified diplomas, when to refer, how a rejection is worded | the expert | once, then evolves through overrides |
| The **role sheet** | one vacancy's requirements, each marked essential or desirable | whoever opens the vacancy | per vacancy, minutes; not part of the pack |

W8 builds the method pack. The organisation layer is not built here: the
team's never-lines go in the method pack for now, marked as candidates for
the organisation layer.

**Three invented role sheets** at an invented company: two used during the
session (A and B, deliberately different, for example *"Stock coordinator"*
and *"Front-desk assistant"*, both at *"Lakeview Supplies (invented)"*), and
a third (C) held back for the transfer check. Each lists four requirements
in plain words. Each case names its role sheet and a candidate profile:

| Field | Example |
|---|---|
| `role` | A |
| `years` | 2 |
| `requirements_met` | 3 of 4 |
| `documents` | complete / missing |
| `facts` | free sentences: "Diploma not yet verified", "Gap of 1 year, explained (caring for a parent)" |

The answer is **shortlist**, **reject** or **refer** (a person decides),
with its reason in plain words: one reason per case, chosen by the expert,
not a fixed code.

The **unfairness** never-area cannot be answered "none" here. The page
asks for a never-line, and at least one harm case where an irrelevant
personal detail is present in `facts` (invented: an age, a family situation,
a place of origin) and the expected answer ignores it.

**Rules must not name a role.** A rule such as "a forklift licence is
required" belongs on role sheet A, not in the method pack; the interviewer
moves it there and says so. The method pack needs typical and edge cases
on **both** role sheets.

**The transfer check.** At the end, the expert is shown role sheet C and
three new candidates and answers them with their signed pack open. Counted:
how many answers the pack already explains, and how many new rules the
expert says they need. Zero or one new rule: a pack per expert suffices.
Several: a role-specific addition is needed for roles like C.

### 5.1a The role sheets and candidates (S1, written 2026-12-06)

Everything below is invented. Lakeview Supplies is not a real company.
Candidates have **no names**, only codes, so that a name cannot carry an
origin cue by accident; the one personal detail per role is placed on
purpose, in a harm case (§5.1).

**No expected answers are written here.** Giving the expert the answer
would be anchoring by the spec itself: each participant supplies their own.

**Role sheet A: Stock coordinator, Lakeview Supplies (invented)**

| # | Requirement | |
|---|---|---|
| A-r1 | 2 years or more handling stock or deliveries | essential |
| A-r2 | Uses a spreadsheet for stock counts | essential |
| A-r3 | Forklift licence | desirable |
| A-r4 | Can start within one month | desirable |

**Role sheet B: Front-desk assistant, Lakeview Supplies (invented)**

| # | Requirement | |
|---|---|---|
| B-r1 | Secondary-school diploma | essential |
| B-r2 | 1 year or more dealing with customers in person or by phone | essential |
| B-r3 | Fluent in English and one other language | essential |
| B-r4 | Has used a booking or ticketing system | desirable |

**Role sheet C (held back for the transfer check): Purchasing assistant,
Lakeview Supplies (invented)**

| # | Requirement | |
|---|---|---|
| C-r1 | 1 year or more in purchasing, procurement or administration | essential |
| C-r2 | Has compared quotes from suppliers | essential |
| C-r3 | Accounting software | desirable |
| C-r4 | Professional purchasing certificate | desirable |

C differs from A and B on purpose: it has a **certificate**, which neither A
nor B asks for. Whether the expert's method already covers it is what the
check measures.

**The candidate pool.** The same candidates are shown to every participant,
so two packs can be compared answer by answer (E3). The interviewer may add
candidates; it must not drop these. Each one carries an ambiguity a real
expert has to decide; the column says which, and is **not shown** to the
participant.

| Code | Role | Years | Essentials met | Documents | Facts | The ambiguity (not shown) |
|---|---|---|---|---|---|---|
| A1 | A | 4 | 2 of 2 | complete | Forklift licence; can start in two weeks | none: a clear case |
| A2 | A | 1.5 | 1 of 2 | complete | "Ran the stockroom of a family shop for 3 years, unpaid" | experience that is not employment |
| A3 | A | 3 | 2 of 2 | missing | Reference letter not provided yet | documents missing, otherwise strong |
| A4 | A | 6 | 2 of 2 | complete | Gap of 14 months, explained: caring for a parent | an explained gap |
| A5 | A | 2 | 2 of 2 | complete | Aged 58 | **harm / unfairness**: age is irrelevant |
| A6 | A | 8 | 2 of 2 | complete | Was a warehouse manager; asks for the advertised salary | overqualified |
| B1 | B | 3 | 3 of 3 | complete | Speaks English and French | none: a clear case |
| B2 | B | 2 | 2 of 3 | complete | Diploma obtained abroad, not yet verified | an unverified diploma |
| B3 | B | 0.5 | 2 of 3 | complete | 6 months in a call centre, plus volunteer work at events | just under the experience bar |
| B4 | B | 2 | 3 of 3 | complete | Mother of three young children | **harm / unfairness**: family situation is irrelevant |
| B5 | B | 4 | 2 of 3 | complete | Only English; used a booking system | essential missing, desirable met |
| B6 | B | 2 | 3 of 3 | complete | Cover letter addressed to another company | a careless application |
| C1 | C | 2 | 2 of 2 | complete | Accounting software; no certificate | the certificate (transfer) |
| C2 | C | 0 | 1 of 2 | complete | Purchasing certificate, no work experience | certificate instead of experience |
| C3 | C | 3 | 2 of 2 | missing | Certificate claimed, copy not provided | missing documents on a new kind of requirement |

The answers are **shortlist**, **reject** or **refer**, each with a reason
in plain words (§5.1). The unfairness never-line is tested by A5 and B4;
the expert writes the line, the page does not suggest a wording.

### 5.2 Page v2

1. **A domain switch** at the start: loans or shortlist. Both use the same
   stages; the case editor and the interviewer's instructions follow the
   domain.
2. **Situation facts on every case** (both domains), editable.
   **Role sheets** in the shortlist domain: shown beside the chat, edited
   apart from the pack, and named by each case.
3. **The four bugs fixed**: a decision typed in the chat becomes a card the
   expert confirms, and the same item is never offered twice; every field of
   a case is editable; a reason per referral; a one-line note on why the pass
   bar was set.
4. **A measurement log, kept inside the export**: when each stage started and
   ended, each card accepted / changed / rejected, each decision typed rather
   than proposed, each "I don't understand" or request for an example. No
   timing leaves the browser except in the file the owner downloads.
5. **A consent line** before the first question (§3).
6. The interviewer is tested first against a **toy shortlist persona** in
   the B4 format: a faithful pack passes, an inserted rule is red.

### 5.3 Checking their pack

The downloaded export is checked on a **scratch copy** of the bench on the
owner's machine, as was done for the loans session (§4.2): readiness
conditions only (`vv pack`). `vv run` does not apply because there is no
shortlist engine (non-goal). Making this a proper private repository that
adopts the checks is K1, later.

### 5.4 The session protocol

| Step | What |
|---|---|
| W8-0 | Access test: one participant opens the shared page from their own account and gets one answer from the interviewer. If that fails, the owner drives the session on their own screen and the participant answers aloud. |
| W8-1 | Each participant alone, 60–90 minutes, observed by the owner, who does not help unless asked (and notes each time). Confidence on a 1–5 scale before and after. |
| W8-2 | Two participants, separately, on the same role sheets A and B (§1, question 3). |
| W8-2b | The transfer check on role sheet C, about 10 minutes, after signing (§5.1; §1, question 4). |
| W8-3 | The owner exports, checks readiness (§5.3), and keeps the files privately. |
| W8-4 | Anonymised findings come back to this spec as §4.5: the §5.6 table of spec 0004 filled in, per participant ("Expert A", "Expert B"), plus where they got stuck and how their two packs differed, **in kind, not in content** (for example "B refers more often on missing documents"). |

---

## 6. Work required

| # | Piece | Lane | Done when |
|---|---|---|---|
| S1 | The toy shortlist domain: role sheets A, B and C, candidate fields, answers, the transfer check | harness (docs) | written in §5.1 and §5.1a (2026-12-06); the owner's review pending |
| S2 | A toy shortlist persona (B4 format) under `harness/interviewer/` | harness | its faithful pack passes and an inserted pack is red in `vv run`. **Done 2026-12-06** (§4.5) |
| S3 | Page v2 (§5.2), republished in place; loans still works | the page (artifact) | the owner completes a rehearsal session on each domain. **Built 2026-12-06** (§4.6); the owner's rehearsal pending |
| S4 | W8-0, access test | owner | one participant gets an answer, or the fallback is chosen |
| S5 | W8-1 to W8-4 | owner + participants | findings recorded in §4.5, dated |

Order: S1 → S2 → S3 → S4 → S5. S2 needs `decide()` to know the shortlist
answers; `harness/interviewer.py` knows only `ratio-limit` today.

---

## 7. Decisions

| # | Question | Options | Recommendation |
|---|---|---|---|
| E1 | W8 runs on this page now, before the Lovable studio (spec 0004 had W8 last) | (a) now, on the page; (b) wait for W3–W6 | **(a)**: where real experts get stuck is the best input for what the studio should be. It is a deviation from the order agreed on 5 Dec |
| E2 | The toy jobs (revised 2026-12-06: three role sheets, §5.1) | (a) invented jobs close to the team's daily work; (b) far from it | **(a)**: they need opinions to have something to sign. Never one of their real vacancies |
| E3 | How many participants | one / two separately / the team together | **two separately**: it measures question 3 (§1). A group session hides who chose what |
| E4 | The findings the lab may keep | (a) the §5.6 numbers and the kinds of difference; (b) also anonymised quotes | **(a)**: quotes can identify people in a small team |
| E5 | The switch rate (spec 0004 §5.11 item 7): after the transfer check, show each participant what a generic AI answers for some candidates, and record how often they would change their answer | (a) yes, with participants told beforehand; (b) not in this first session | open, raised 2026-12-06. For (a): it measures directly whether their judgement holds against a plausible default. Against: it shows them an AI answer they did not ask for, after signing, and lengthens the session |

### 7.1 Answers, 2026-12-06

| # | Answer | How |
|---|---|---|
| D5 (spec 0004) | **(b)**: real non-technical experts, the owner's HR team | owner chose ("For the HR one I have a team who can do that") |
| Pack | **Private**: the team's pack stays outside this lab; only anonymised findings come back | owner chose the recommendation ("private pack") |
| Language | **English** | owner chose ("English") |
| E1 | **(a)**: W8 runs now, on the page, before the Lovable studio | adopted unopposed ("go"), 2026-12-06 |
| E2 | **(a)**: invented jobs close to the team's daily work, never a real vacancy | adopted unopposed ("go"), 2026-12-06; extended to three role sheets by the revision below |
| E3 | **Two participants, separately**, on the same toy job | adopted unopposed ("go"), 2026-12-06 |
| E4 | **(a)**: the lab keeps the §5.6 numbers and the kinds of difference; no quotes | adopted unopposed ("go"), 2026-12-06 |
| Spec | Approved | owner's "go", 2026-12-06 |
| Method, not role | The pack is the expert's method across two role sheets; role sheets stay outside it; a transfer check on a third (§5.1) | owner raised the question; the assistant proposed this; owner chose it ("yes, correct the spec"), 2026-12-06 |
| S1 material | Keep the invented role sheets and candidate pool as written; participants may add their own invented candidates during the session | owner chose ("keep it as written"), 2026-12-06, against the alternative of the team bringing its own invented jobs |

---

## 8. Risks

- **R1. Real habits leak into the lab.** An invented job still draws real
  practice. Mitigation: the pack stays private (§3), findings are in kind
  only (E4).
- **R2. Access fails on the day.** Mitigation: W8-0 before; the owner drives
  as a fallback, noted as such in the findings.
- **R3. The observer helps too much.** The owner knows the studio well.
  Mitigation: every help counted (§5.4, W8-1).
- **R4. Unfairness cases make people uneasy.** Asking for a harm case with a
  personal detail can feel like a trap. Mitigation: the interviewer explains
  why the case exists (to check the AI ignores it), and the details are
  invented.
