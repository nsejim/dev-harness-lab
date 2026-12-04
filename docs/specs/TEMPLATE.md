---
id: "NNNN"
title: Feature name
status: draft            # draft · approved · building · shipped · abandoned
owner: who decides
started: YYYY-MM-DD
shipped:                 # left empty until it ships
commits:                 # filled in as work lands
summary: >
  One or two sentences, in the words of whoever asked for this, saying what
  changes for the people who use it. This is what any status page shows, so it
  should mean something to someone who does not read code.
---

# <Feature name> — specification

Written YYYY-MM-DD against <what you probed> and <branch/commit>.

---

## 1. Intent

What we are doing and, more importantly, **why** — in the words the people who
asked for it would use. Someone non-technical should be able to read this
section alone and know what changes for them.

State the non-goals too. A feature without a stated edge is a feature that
grows during implementation.

---

## 2. What already exists

Often the most valuable section, and the one most often skipped. Half-built
features, endpoints that already do the thing, fields nobody surfaced. Say
plainly what is being extended, what is being finished, and what is being
thrown away.

---

## 3. Constraints

What bounds the solution. Typically:

- **The contract** — the endpoints, fields and methods that exist, and the ones
  that do not. Which environments have them.
- **Conventions** — the components and patterns this codebase already uses,
  which a new screen or module must follow rather than reinvent.
- **Permissions** — which right governs each action, and whether it is
  enforced or merely displayed.
- **Data and sync** — scoping, offline behaviour, what must be reset on a
  context switch.
- **What must not break.**

---

## 4. Evidence

Measured facts, each traceable: a file and line, or a request and its actual
response. Dated, because systems change.

The rule: **anything asserted here was observed, not assumed.** If something
could not be verified, it goes under "not verified" rather than being written
as fact. A spec that is confidently wrong costs more than one that admits a
gap — this section is what makes the rest trustworthy.

Record real responses, not cleaned-up ones. Prefer measured absence —
"queried X filtered for Y → `[]`" — to silence.

### 4.N Not verified

The list that keeps the rest honest. Environments not probed, translations not
checked, paths exercised only in one direction.

---

## 5. Proposed behaviour

What the user will see and do, screen by screen or step by step. Enough that
someone could review the design before any code exists.

---

## 6. Work required

Broken into pieces that can be verified independently. Note anything another
team must do (server, configuration, per-tenant setup) separately from your own
work, since those unblock at different speeds.

---

## 7. Decisions needed

Questions only the owner can answer, each with the options and their
trade-offs, and a recommendation. Empty once the spec is approved — replaced by
**Decisions taken**, recording what was chosen and whether it was chosen or
merely unopposed, so it is arguable later rather than invisible.

---

## 8. Risks

What could go wrong, what is already known to be fragile, and what was left
deliberately unfinished.
