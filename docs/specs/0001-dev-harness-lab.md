---
id: "0001"
title: Dev harness lab
status: building         # draft · approved · building · shipped · abandoned
owner: Jimmy (playing the product owner)
started: 2026-12-04
shipped:
commits:
summary: >
  A toy "loan affordability" project used to learn, end to end, how a harness
  lets any AI tool (Claude Code on the web, ChatGPT Codex, Lovable) propose a
  change, runs the same checks on every change whoever wrote it, merges what
  passes and publishes it, and to measure how fast and how reliably that works.
---

# Dev harness lab: specification

Written 2026-12-04 against: the lab brief (`dev-harness-lab-brief.md`), the
"Harness way of working" one-pager (2GuiZ, cited by title only, see D2), this
Mac's tooling, and the GitHub API for account `nsejim`. No branch or commit
exists yet.

> **Revised 2026-12-04 at the owner's request.** The first draft framed the lab
> as a rehearsal for another project and its release criteria. The owner asked
> for the lab to be **pure self-training, independent of any project**. The
> brief was rewritten to match. Every reference to that project was removed
> from this spec, that project's release criteria became the lab's own
> **targets**, and D1 (what to do with a brief that named that project) is
> resolved; see §4.1 and §7.

---

## 1. Intent

**What.** Build the development harness once, on a toy, so its moving parts are
understood before they are used for real. Three tools play the people who change
the product:

- **Claude Code on the web** and **ChatGPT Codex** change the engine, rules,
  cases and agent skill in `dev-harness-lab`, each on its own branch (`claude/…`,
  `codex/…`).
- **Lovable** builds the one-screen UI in `dev-harness-lab-ui` on a `lovable`
  branch.
- **The harness** (Jimmy + Claude Code) owns `harness/`, `deploy/`, `.github/`.

Every change arrives as a pull request. The same checks run on it whatever tool
wrote it. Green merges itself, and red is blocked with the reason shown on the
pull request. After each merge the harness publishes the UI and a scores page
(`/vv`) to GitHub Pages ("dev"). A version tag freezes a "demo" copy (standing in
for acceptance).

**Why.** Self-training: Jimmy learns the architecture by building it once,
independent of any project, so it can later be applied anywhere with known
costs and limits. The lab must bring back **real numbers** against its targets
(section 5.8), not an impression that "it worked".

**Non-goals.**

- No real credit logic, no real data, nothing from any real project (§3.1).
- No server, no acceptance or production environment. Pages is the only "dev",
  and a tag is the only "acceptance".
- No AI gateway, no shadow mode, no kill switch. Those belong to the real
  project's later phases.
- No polish: one screen, four cases, one toy agent. Breadth of the loop
  matters, not depth of any lane.
- Nothing installed on the Mac beyond what is already there (§4.2).

---

## 2. What already exists

Measured 2026-12-04. **Nothing yet: this is a greenfield build.**

- The lab folder contains only `dev-harness-lab-brief.md` (and now this spec).
  It is not a git repository.
- `nsejim/dev-harness-lab` exists since 2026-12-04 10:30 UTC: public, **empty**
  (no commit, no branch, no README), with none of the setup settings applied yet
  (§4.3.1). `nsejim/dev-harness-lab-ui` does not exist yet.
- Reusable outside the lab: the `spec` skill and its template (copied to
  `docs/specs/TEMPLATE.md`), and cached Docker images `python:3.12-slim`,
  `node:22` and `zenika/alpine-chrome` (§4.2).

---

## 3. Constraints

### 3.1 Content (hard)

- **Toy content only**: an invented affordability ratio, one invented threshold
  rule, four invented cases. Nothing from any real project or organisation goes
  into the repository, the commit messages, the Claude/Codex/Lovable sessions
  or the Pages site. That includes names in file paths and in this spec.
- Both repositories are **public** (fake content). Anything committed is
  published.

### 3.2 Process

- Spec first: no code before this spec is `approved`.
- **Commit and push only when Jimmy asks.**
- Decisions in section 7 are the owner's, not the implementer's.

### 3.3 Environment

- Local work runs in **Docker** only. The Mac has Docker Desktop 28.0.4 (§4.2).
  Nothing new is installed with brew/npm/pip on the host.
- GitHub Free features only: rulesets with required checks, auto-merge and Pages
  are expected to work on public repositories (stated in the brief, **not
  verified** here, see §4.5).
- CI runners are linux/amd64, the Mac is arm64 (§4.2). The image must build on
  both, so it uses only multi-arch base images.

### 3.4 Contracts the lanes share

| Contract | Location | Read by |
|---|---|---|
| Repository rules, lane folders, the test command | `AGENTS.md`; `CLAUDE.md` = `@AGENTS.md` + Claude specifics | Codex, Claude Code |
| Cases | `cases/*.json` (one folder) | engine check, agent evaluation, UI browser test |
| Engine API | `engine/openapi.json` | engine contract test, UI contract check |
| Agent skill | `skills/<name>/` (skill, allowed tools, output contract, threshold) | agent evaluation |
| UI tool knowledge | UI repo `LOVABLE.md` / project knowledge: API address, field names | Lovable |
| Test command | `vv run --case <id>` · `vv run` | sessions and CI, identical |

### 3.5 What must not break

- `main` in either repository only ever receives commits whose required check
  was green. **No bypass in steady state.**
- The four cases keep their expected answers unless a pull request in the logic
  lane changes them deliberately.

---

## 4. Evidence

All probes run 2026-12-04 from the Mac (Darwin 25.6.0, arm64), unless stated.

### 4.1 Lab folder

```
$ find . 
.
./dev-harness-lab-brief.md
```

*First draft:* the brief named another project (header and constraints), so
it could not be committed to a public repository.

*Revised 2026-12-04:* the brief was rewritten as a standalone self-training
brief. A search of both the brief and this spec for the earlier project's names
and for the words used to refer to it now finds nothing (the only remaining hit
is the generic rule "nothing from any real project").

### 4.2 Local tooling

```
docker: /usr/local/bin/docker   28.0.4 / server 28.0.4   Docker Desktop aarch64 cpus=10
git, gh, node (v22.17.0 via nvm), python3, brew: present
cached images: python:3.12-slim 144MB · node:22 1.13GB · zenika/alpine-chrome 666MB · nginx:alpine · alpine
```

Container start-up floor, `docker run --rm python:3.12-slim python -c 'print("ok")'`,
three runs, image cached: **0.32 s · 0.35 s · 0.47 s**. Container start-up alone
leaves the "session loop < 10 s" target with a wide margin on the Mac. That is an
upper bound on overhead only; no case has been run yet.

### 4.3 GitHub

```
$ gh auth status   → logged in as nsejim, scopes: admin:public_key, gist, project, read:org, repo
$ gh api repos/nsejim/dev-harness-lab      → 404 Not Found
$ gh api repos/nsejim/dev-harness-lab-ui   → 404 Not Found
$ gh api user --jq .plan.name              → null   (token cannot read the plan)
```

The first probe ran at about 11:10 CET, before the repository was created.

#### 4.3.1 Repository created: probe 2026-12-04 11:31 CET

```
$ gh api repos/nsejim/dev-harness-lab
  visibility public · default_branch main · created_at 2026-12-04T10:30:59Z
  allow_auto_merge false · delete_branch_on_merge false · has_pages false
  allow_squash_merge true · allow_merge_commit true · allow_rebase_merge true
$ …/contents                          → 404 "This repository is empty."
$ …/commits                           → 409 "Git Repository is empty."
$ …/branches                          → []
$ …/rulesets                          → []
$ …/branches/main/protection          → 404 "Branch not found"
$ …/actions/permissions               → enabled true · allowed_actions all
$ …/actions/permissions/workflow      → default_workflow_permissions read · can_approve_pull_request_reviews false
$ …/pages                             → 404
$ gh api repos/nsejim/dev-harness-lab-ui → 404
```

Against the brief's GitHub setup:

| Setup step | State |
|---|---|
| 1. Public repo | done. It was created **without** a README, unlike the brief, which suits D6(a): the skeleton becomes the first commit |
| 2. Allow auto-merge · delete head branches | **not yet** (both false) |
| 3. Ruleset on `main` | **not yet** (none). As D6(a) proposes, it waits until the skeleton is pushed |
| 4. Workflow permissions read and write · Actions may create pull requests | **not yet** (read · false) |
| 5. Pages source: GitHub Actions | **not yet** (no Pages site) |
| 6–8. Claude web, Codex, Lovable access | not observable from here |

With an empty repository, the 404 on rulesets and Pages in §4.3 is now
explained rather than assumed.

#### 4.3.2 Re-probe 2026-12-04 11:57 CET

```
$ gh api repos/nsejim/dev-harness-lab   → allow_auto_merge true · delete_branch_on_merge true · has_pages false
                                          pushed_at 2026-12-04T10:31:00Z (unchanged: still empty)
$ …/rulesets                            → []
$ …/actions/permissions/workflow        → default_workflow_permissions read · can_approve_pull_request_reviews false
$ …/pages                               → 404
$ gh api repos/nsejim/dev-harness-lab-ui → 404
```

So step 2 is **done**, and steps 4 and 5 are still **not done**. Step 3 is waiting,
as intended. *Not verified:* whether GitHub lets Pages be set to "GitHub
Actions" while the repository has no commits. If the settings page refuses,
step 5 moves to after the skeleton push.

#### 4.3.3 Re-probe 2026-12-04 12:00 CET

```
$ …/actions/permissions/workflow  → default_workflow_permissions write · can_approve_pull_request_reviews true
$ …/pages                         → build_type workflow · html_url https://nsejim.github.io/dev-harness-lab/
                                    public true · https_enforced true · status null
$ …/rulesets                      → []
repository still empty (pushed_at 2026-12-04T10:31:00Z); dev-harness-lab-ui → 404
```

Steps 2, 4 and 5 are **done**. This also settles the open point in §4.3.2: Pages
*can* be set to "GitHub Actions" on an empty repository. Step 3 (ruleset) waits
for the skeleton push, per D6(a). The site will be at
`https://nsejim.github.io/dev-harness-lab/`, with `/vv` beneath it.

#### 4.3.4 Ruleset: probe 2026-12-04 12:27 CET

After the docs-only first commit `062bb19` (D6):

```
$ gh api repos/nsejim/dev-harness-lab/rulesets/28742007
  name main · target branch · enforcement active · bypass_actors []
  conditions: include ~DEFAULT_BRANCH
  rules: deletion · non_fast_forward
         pull_request {required_approving_review_count 0, allowed_merge_methods [squash],
                       dismiss_stale false, thread_resolution false, code_owner false}
         required_status_checks {required_status_checks [], strict false}
$ gh api repos/nsejim/dev-harness-lab/rules/branches/main
  → deletion · non_fast_forward · pull_request · required_status_checks
```

This matches the proposed setup, with no bypass. The status-check rule is
switched on with an **empty** list. *Not verified:* whether an empty list blocks
anything. It is expected to block nothing, and becomes meaningful once
`harness` is added after the skeleton pull request's first run.

The rulesets, Pages and Actions-permission probes on `dev-harness-lab` also
returned 404, which is consistent with the repository not existing.

### 4.4 Architecture source

The "Harness way of working" one-pager (2GuiZ) was read on 2026-12-04. What this
spec takes from it: lanes push to their own branches. The same checks run
whoever wrote the change ("reference cases scored, agent evaluations, API
contract respected, screens tested on cases, each lane in its own folders").
Green merges automatically. The harness combines the latest green UI, engines,
skills and harness into one version. There are three loops: session (seconds,
never blocks), pull request (minutes, blocks only the merge) and dev (minutes
after merge). The merge gate is decided by the checks; the release gate by
the product owner on scores. It is cited by title only (D2).

### 4.6 Skeleton built: Mac, 2026-12-04 ~12:45 CET

Branch `harness/skeleton`, via `bin/vv` (Docker image `dev-harness-lab:local`):

```
$ time bin/vv run            → 11.45 s total on first run (includes building the image)
$ bin/vv run                 → ✅ green · Engine 4/4 · agent explainer 4/4 (threshold 100%) · exit 0
$ bin/vv run --case c01-comfortable   (×3, image built) → real 0.53 · 0.58 · 0.53 s
```

Deliberate break, `max_ratio` 0.40 → 0.35 (restored afterwards):

```
$ bin/vv run → ❌ red · Engine 3/4 · agent 3/4 · exit 1
  c03-at-limit | approve (0.4) | decline (0.4) | decision decline ≠ approve; reasons … | FAIL | FAIL
```

Lane map, `allowed(branch, path)`: `claude/…`+`engine/` ✓ · `codex/…`+`cases/` ✓
· `claude/…`+`.github/` ✗ · `codex/…`+`AGENTS.md` ✗ · `harness/…`+`deploy/` ✓ ·
`lovable`+`engine/` ✗ (no lane) · `main-hack`+`cases/` ✗ (no lane).

**Corrections against §5 (2026-12-04):**
- The command is **`bin/vv`**, not a bare `vv`, so that it needs no
  installation. It picks Docker when available and `python3` otherwise
  (`VV_NATIVE=1` forces `python3`).
- The lane map has to say where root files and `docs/` belong. They are in the
  **harness** lane; the logic lane is `cases/ engine/ skills/` only.
- Cases carry `expected.ratio` as well as the decision and reasons, so the
  "gap" column can show a numeric difference, not only a mismatch.
- The `harness` workflow in this pull request does steps 1 and 3 only: lane
  check, scores, the comment on the pull request and the verdict. Auto-merge
  (step 4) and Pages (step 5) come in later pull requests.

### 4.7 First push of the skeleton: refused, 2026-12-04 12:33 CET

```
$ git push -u origin harness/skeleton
 ! [remote rejected] harness/skeleton -> harness/skeleton (refusing to allow an OAuth App
   to create or update workflow `.github/workflows/harness.yml` without `workflow` scope)
```

The `gh` token on the Mac has `repo` but not `workflow` (§4.3). Any push that
touches `.github/workflows/` needs that scope, so this affects every
harness-lane change, not only this one. Fix: the owner runs
`gh auth refresh -h github.com -s workflow`. *Worth watching:* the same rule
may apply to Claude web, Codex and Lovable if they ever touch a workflow. That
is acceptable, because workflows are harness-lane only.

*Revised 12:40:* after the owner added the scope, `gh auth status` showed
`'workflow'`, but `git push` was **refused again**. Git takes its credential from
the macOS keychain (`credential.helper osxkeychain` in
`/opt/homebrew/etc/gitconfig`), which holds an older token, not `gh`'s. Pushing
with `git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push`
worked. No configuration was changed. To make it permanent the owner can run
`gh auth setup-git`; that is the owner's choice.

### 4.8 First pull request: #1, 2026-12-04

```
push of harness/skeleton        11:39:54Z  (12:39:54 CET)
run 47327246633 created         11:40:00Z
scores comment posted           11:40:23Z  → push → table on the pull request: 29 s
job duration                    23 s, conclusion success
comment: lanes ✅ 'harness/skeleton' (harness lane), 29 file(s) · vv ✅ green · Engine 4/4 · agent 4/4
```

### 4.9 Pull request #1 merged by hand, and the ruleset completed (2026-12-04)

```
ruleset 28742007 required_status_checks → [{"context":"harness","integration_id":15368}], strict false
PR #1  merged by nsejim 13:35:11Z → 18d980b (squash); head branch deleted automatically
run on main (push) 13:35:15Z → 13:35:44Z success  → merge → harness green on main: 33 s
```

Step 4 adds `.github/workflows/automerge.yml`, which runs `gh pr merge --auto --squash`
with `GITHUB_TOKEN` on every pull request when it opens. A `pull_request`
workflow runs from the pull request's own branch, so **#2 is expected to turn
on auto-merge for itself**. That is the first test of D5.

### 4.10 Step 4: auto-merge, measured 2026-12-04

```
PR #2 harness/auto-merge   push 13:36:06Z · auto-merge enabled 13:36:17Z by app/github-actions
                           harness pass 20 s · merged 13:36:39Z by app/github-actions → 224f97c
                           push → merged, no click: 33 s
PR #3 claude/tighten-limit commit 1: max_ratio 0.40 → 0.35, push 13:39:43Z
                           harness FAIL 18 s · auto-merge enabled · mergeStateStatus BLOCKED · state OPEN
                           commit 2: c03 monthly_debts 600 → 475 (ratio 0.35), push 13:40:24Z
                           merged 13:40:56Z by app/github-actions → 759e8f3
                           fix push → merged, no click: 32 s
```

So the brief's step 4 test **passes**: the break was blocked, and the fix merged
with no click. #2 also turned auto-merge on for itself, as predicted in §4.9.

**R2 confirmed, measured:** a merge made through `GITHUB_TOKEN` starts **no
workflow on `main`**.

```
manual merge #1 18d980b 13:35:11Z → harness push run created 13:35:15Z (4 s)
auto-merge  #2 224f97c 13:36:39Z → gh api …/commits/224f97c/check-runs → total_count 0 at 13:39:19Z (2 min 40 s)
gh run list --branch main → only the 18d980b run
```

`main` is therefore not re-checked after an auto-merge, and step 5's publish
would never fire. See D10.

### 4.11 D10 in place: app-driven auto-merge, measured 2026-12-04

The owner created GitHub App `nsejim-harness-lab` (App ID in repository variable
`HARNESS_APP_ID`, key in secret `HARNESS_APP_PRIVATE_KEY`, both set ~18:42Z) and
installed it on `dev-harness-lab`.

```
PR #5 harness/app-automerge  push 18:43:00Z
  auto-merge enabledBy app/nsejim-harness-lab · harness pass 33 s
  merged 18:43:47Z by app/nsejim-harness-lab → 17aac99
  harness push run on main created 18:43:51Z → merge → main run starts: 4 s
```

R2 is **resolved**: an app-made merge starts `on: push` workflows exactly like a
manual merge (§4.9: 4 s as well). `gh api repos/…/installation` returns 401
with a user token (it needs the app's own token), so the installation was
verified by its effect, not by reading it.

### 4.12 Step 2: Claude Code web session, 2026-12-04

**Source:** the session's own report, pasted to this conversation by the owner.
It was not observed directly from here. The prompt asked for no file changes
and no pull request. The session reported `git status` clean.

```
docker info  → failed to connect to the docker API at unix:///var/run/docker.sock;
               … connect: no such file or directory   (client present, no daemon)
python3 --version → Python 3.13.18
bin/vv run --case c01-comfortable (×3) → green, exit 0 · 0.146 · 0.093 · 0.115 s   (python3 fallback)
bin/vv run → green · Engine 4/4 · agent 4/4 (threshold 100%) · 0.104 s
echo "$VV_PROBE" → empty line
curl https://api.github.com → 200 · curl https://pypi.org/simple/ → 200
branch → claude/gallant-mendel-1x1k2l
```

Findings:
- **No Docker in Claude Code web** (R1 happened). The `python3` fallback in
  `bin/vv` (§4.6) made the session loop work anyway, at about **0.1 s per
  case**, which is faster than the Mac's Docker path (0.53–0.58 s) because no
  container starts.
- **"Same command" holds, but not the same runtime.** The session ran Python
  3.13.18 natively; the image uses 3.12. With stdlib-only code this has caused
  no difference so far. It would matter as soon as either side gains a
  dependency, and it is logged as risk R7.
- **Network: yes** (GitHub and PyPI reachable), at the environment's default
  network level.
- **Env vars: not established.** `VV_PROBE` was empty. The session explained
  that the variable was saved to the environment after the session started,
  and only applies to new or resumed sessions. That explanation is the
  session's, not verified. It needs a **fresh session** that only runs
  `echo "$VV_PROBE"`.
- **Branch prefix `claude/` confirmed** for Claude Code web (R4's assumption
  holds for this tool), with a generated suffix (`gallant-mendel-1x1k2l`).

#### 4.12.1 Second run, same branch, 2026-12-04

Again the session's own report, pasted by the owner:

```
docker info → exit 1, same "no such file or directory" on /var/run/docker.sock
bin/vv run --case c01-comfortable (×3) → green · 0.125 · 0.076 · 0.080 s · bin/vv run → green 0.081 s
echo "$VV_PROBE" → hello
curl api.github.com → 200 · pypi.org → 200
branch → claude/gallant-mendel-1x1k2l   (same as the first run)
```

**Env vars: yes.** An environment variable set in the web environment reaches
the session's shell. The branch is unchanged, so this was most likely the
earlier session **resumed**, not a new one. That is consistent with the
explanation in §4.12 that variables apply when a session starts or resumes, but
it does not prove it. Step 2 is complete.

### 4.13 Docker in Claude Code web: daemon yes, image build no; fixed 2026-12-04

**Docs** ([cloud-environments](https://code.claude.com/docs/en/cloud-environments.md),
read 2026-12-04 by a docs-lookup agent): `docker`, `dockerd` and `docker compose`
are installed, and "Docker is available for running containerized services"
(via `docker compose up`). Setup scripts run as root. Background processes
started by a setup script are *not* kept, so a daemon must be started per
session (by asking Claude, or with a SessionStart hook). There is no mention of
the daemon starting by itself, or of networking inside build containers.

**Session's own report** (pasted by the owner):

```
whoami → root · sudo -n true → sudo-ok
dockerd started in background → docker info OK after ~2 s · server 29.9.3 · overlayfs · cgroup v1 deprecation warning
daemon pulled python:3.12-slim → OK (the daemon gets through the session's network proxy)
bin/vv run --case c01-comfortable (×3) → exit 1 · 12.0 / 7.6 / 7.6 s until the error
  deploy/Dockerfile: apt-get update → Err:1 http://deb.debian.org/debian trixie InRelease · Could not resolve 'deb.debian.org'
container HTTPS to pypi.org → CERTIFICATE_VERIFY_FAILED: self-signed certificate in certificate chain
echo CLAUDE_CODE_REMOTE → true
```

Findings:
- **Docker can be started in a web session** (as root, in ~2 s), but **build and
  run containers have no direct network**: there is no DNS, and HTTPS goes
  through a proxy whose certificate they do not trust. Anything that downloads
  inside a container fails there.
- **Two harness bugs exposed:** (1) the image needed the network
  (`apt-get install git`, only for the lane check); (2) `bin/vv` chose Docker
  whenever a daemon answered, so a failed build **failed the run instead of
  falling back**.
- `CLAUDE_CODE_REMOTE=true` distinguishes a web session from the Mac.

**Fix (this pull request), measured on the Mac:**
- The image is now `python:3.12-slim` + `COPY` only, so it builds offline.
  `vv lanes` always runs on the host's `python3`, since it needs git.
- `bin/vv run` falls back to `python3` if the image cannot build. CI sets
  `VV_DOCKER=1` so that a broken image fails the check instead.

```
fresh image build + one case → 1.75 s (was 11.5 s with apt) · cached → 0.62 s
docker run --network none … dev-harness-lab:local run → ✅ green   (works offline)
DOCKER_HOST=unix:///nonexistent VV_DOCKER=1 bin/vv run → "VV_DOCKER is set but Docker is not available" · exit 1
DOCKER_HOST=unix:///nonexistent bin/vv run → ✅ green (python3 fallback)
```

*Not verified:* the "image build fails → fallback" path was not reproduced on
the Mac, where the build succeeds. It needs a web session with the daemon
started.

### 4.14 SessionStart hook (D11), Mac checks 2026-12-04

```
CLAUDE_CODE_REMOTE unset   → harness/session-start.sh: no output, exit 0   (Mac: hook does nothing)
CLAUDE_CODE_REMOTE=true    → "harness: Docker already running", exit 0     (Docker Desktop up)
```

*Not verified until the next web session:* that the hook fires on start and on
resume, that a `setsid`-detached `dockerd` outlives the hook, the start time,
and the first-build time. The hook never fails the session: if `dockerd` does
not come up within 20 s, `bin/vv` uses `python3`.

### 4.15 D11 verified in a new Claude Code web session, 2026-12-04

The session's own report, pasted by the owner. It was a new session, started
after #10 merged. No files changed and no pull request was opened.

```
SessionStart → "harness: Docker daemon started in 1 s; bin/vv run will use the lab image"
docker info --format '{{.ServerVersion}}' → 29.9.3 · no lab image before run 1
bin/vv run --case c01-comfortable → green ×3, no "falling back" warning
  run 1: 6.738 s (builds dev-harness-lab:local, 178 MB) · run 2: 0.722 s · run 3: 0.615 s
bin/vv run → 0.641 s · exit 0 · Engine 4/4 · agent 4/4 · c03 approve (0.35)
```

The open points of §4.14 are settled for session **start**. The hook fires, a
detached `dockerd` outlives it (1 s to come up), and the offline image builds
in about 6 s. With Docker, a case costs about 0.6–0.7 s in a web session,
almost all of it container start-up; four cases cost the same as one. **R7 is
closed for the Docker path:** web sessions now run CI's image (Python 3.12).
*Still not verified:* the hook on session **resume**.

### 4.16 Step 5: first publish failed, 2026-12-04

PR #12 (`vv site` + `publish.yml`, build and deploy **in one job**) merged at
20:40:56Z (`eceb110`, by the app). `publish` then ran, but failed three times:

```
run 47421061201 attempt 1  upload-pages-artifact@v3 → "Artifact github-pages.zip successfully finalized" (2367 B)
                           deploy-pages@v4, ~1 s later → "Found 0 artifact(s)" → No artifacts named "github-pages"
           attempt 2 (re-run of failed job) → "Found 2 artifact(s)" → Multiple artifacts named "github-pages"
run 47422627176 (fresh, workflow_dispatch 20:50:22Z) → "Found 0 artifact(s)" again
https://nsejim.github.io/dev-harness-lab/vv/ → 404
```

Reading: listing artifacts works (attempt 2 saw both), but an artifact uploaded
in the **same job** about 1 s earlier was not yet visible. **Re-running a
failed Pages job is no recovery**, because attempts share artifacts. The
`actions/deploy-pages` README shows build and deploy as separate jobs, and
pins the same versions used here (`upload-pages-artifact@v3`,
`deploy-pages@v4`). Fix: split into `build` and `deploy` (`needs: build`).
*The cause is inferred, not proven;* the next merge tests it.

#### 4.16.1 Fixed: two jobs, 2026-12-04

```
PR #13 merged 20:53:57Z by app → 6910f84
publish run 47423231015 created 20:54:00Z · success 20:54:34Z (build job, then deploy job)
https://nsejim.github.io/dev-harness-lab/vv/scores.json → commit 6910f84 · ok true · 4/4 · 4/4 · built 20:54:11Z
  first seen live 20:54:30Z → merge → page updated: 33 s
/vv/ → 200 · / → 200
```

The split fixed it on the first try. That supports, but does not prove, the
same-job visibility reading. Screenshot of the live page:
[docs/evidence/vv-2026-12-04.png](../evidence/vv-2026-12-04.png).

### 4.17 Step 6: engine API and contract, Mac 2026-12-04

**Correction to §3.4, §5.2 and §5.6:** the contract is `engine/openapi.json`,
not `.yaml`. Python's standard library has no YAML parser, and D3 keeps the lab
stdlib-only. JSON is equally valid OpenAPI 3.0. Those sections now say
`openapi.json`.

Built: `engine/api.py` (stdlib `ThreadingHTTPServer`; `GET /health`,
`GET /cases`, `POST /decide` → `{decision, ratio, reasons, explanation}`;
CORS `*`), `engine/openapi.json`, `harness/schema.py` (validator for the
OpenAPI subset used; it also replaces the skill's ad-hoc check) and
`harness/contract.py`. That last one starts the API on a free port, calls every
declared operation, validates against the contract, checks `/decide` = engine
for every case, and fails if any declared operation has no test. Also
`bin/vv serve` (Docker `-p $VV_PORT:8000`), and `openapi.json` published at
the site root for the UI.

```
bin/vv run (Docker) → ✅ green · Engine 4/4 · agent 4/4 · API contract 10/10
VV_NATIVE=1 bin/vv run → same
break: /decide without "explanation" → ❌ red · API contract 6/10 · per case "$.explanation missing"
break: /explain declared, not tested → ❌ red · "untested: [('/explain', 'post')]"
VV_PORT=8765 bin/vv serve → /health {"status": "ok", "max_ratio": 0.35}
  POST /decide c02 input → decline 0.5 RATIO_OVER_LIMIT + explanation
  OPTIONS /decide (Origin: https://example.lovable.app) → 204 · Access-Control-Allow-Origin: *
```

### 4.18 UI repository created by Lovable: probe 2026-12-04 21:18Z

Owner's screenshot: the Lovable Git panel shows repository
`nsejim/dev-harness-lab-ui`, **branch `main`**, "In sync with GitHub".

```
gh api repos/nsejim/dev-harness-lab-ui → visibility PRIVATE · default_branch main · created 21:17:12Z
  allow_auto_merge false · delete_branch_on_merge false · has_pages false
branches → [main]
commits  → 5f535ad 2026-12-01 Lovable "template: tanstack_start_ts_current-…"
           f83464e 21:16:42Z gpt-engineer-app[bot] "Add Affordability lab decision screen with mock data"
           8b0e9b4 21:17:19Z Lovable "Add project README"
rulesets → 403 "Upgrade to GitHub Pro or make this repository public to enable this feature."
actions/permissions/workflow → read · can_approve false · pages → 404
package.json scripts: dev/build = vite · test = vitest · lockfile bun.lock
vite.config.ts → @lovable.dev/vite-tanstack-config; comment: "nitro (build-only using cloudflare as a default target)"
AGENTS.md → Lovable block between <!-- LOVABLE:BEGIN/END -->; "Rules outside this block are the project's own."
public/mock/cases.json → [{"id":"c01-comfortable","input":{…},"expected":"approve"}, …]
public/mock/decisions.json → decisions match the engine; "explanation" texts written by Lovable
```

Findings:
- **The repository is private**, unlike the brief, and **a private repository
  on GitHub Free cannot have a ruleset** (403, measured). It must be made
  public before step 8.
- **Lovable syncs to `main`.** Its first two commits landed there unreviewed.
  This was harmless because nothing protects `main` yet. The `lovable` branch
  from the brief still has to be set in Lovable.
- **First contract drift, before any check exists:** the mock `cases.json`
  gives `expected` as a string, while the API's `Case.expected` is an object
  (`engine/openapi.json`). Step 8's contract check must compare the mocks with
  the contract, not only the live calls.
- **The UI is TanStack Start built for a Cloudflare Worker (SSR), not a static
  SPA.** GitHub Pages serves static files only, so step 9 needs a static or SPA
  build of this app. *Not verified* whether the Lovable config allows one. See
  R9.
- The UI repo needs its own Actions settings (auto-merge, delete branches,
  workflow write) and the harness app installed (D7, D10). It does **not** need
  its own Pages: the UI is published from this repository (§5.7).

### 4.19 UI repository set up, 2026-12-04 21:20–21:32Z

**Lovable docs** ([GitHub integration](https://docs.lovable.dev/integrations/github),
[git sync overview](https://docs.lovable.dev/integrations/git-sync-overview), read
by a fetch agent). Lovable syncs one branch, chosen in the Git panel's branch
picker; "Create branch" starts from the active branch. Pushes rejected by
protection go to `lovable-sync`. A deleted synced branch makes Lovable move to
`lovable-fallback`. "Do not force-push, rebase, or squash commits that are
already on the synced branch"; `lovable-sync` must be merged "with a merge
commit, not squash or rebase".

**Corrections to the brief's setup for this repository** (from those docs):
- "Automatically delete head branches" stays **off**: `lovable` is the
  long-lived head branch of every pull request, and deleting it would push
  Lovable to `lovable-fallback`.
- **Merge commits only**, not squash: squashing would rewrite Lovable's commits
  and make each later `lovable → main` pull request carry old changes again.
- The lane check in this repository must treat `lovable`, `lovable-sync` and
  `lovable-fallback` as the UI lane.

Probes after the owner's changes:

```
visibility public (was private, §4.18)
branches: lovable 8b0e9b4 (created by Lovable 21:23:22Z) · main 8b0e9b4
allow_auto_merge true · delete_branch_on_merge false · merge_commit true · squash false · rebase false
actions/permissions/workflow → write · can_approve_pull_request_reviews true
variable HARNESS_APP_ID 6062731 (21:29:12Z) · secret HARNESS_APP_PRIVATE_KEY (21:29:29Z, a new key)
ruleset 28785629 "main" active · ~DEFAULT_BRANCH · bypass [] · deletion · non_fast_forward ·
  pull_request {0 approvals, allowed_merge_methods [merge]} · required_status_checks [] (to fill at step 8)
rules on lovable → []
```

*Not verified:* the app's installation on this repository (it is checked by
effect at the first pull request), and that Lovable no longer writes to `main`
(the ruleset would refuse it anyway).

### 4.20 Step 8, part 1: R9 answered and shared harness tools, 2026-12-04

**R9: the UI can be built as a static site.** It was built in Docker
(`oven/bun:1`, bun 1.4.5) from `dev-harness-lab-ui@8b0e9b4`:

```
bun install --frozen-lockfile → 521 packages [24.16s] · bun run build → Worker output (.output/server, wrangler.json);
  .output/public has assets + mock/ but no index.html · 37.8 s total
bunx vite build --config harness/vite.static.config.ts   (same Lovable defineConfig + prerender "/")
  → "[prerender] Prerendered 1 pages: /" → .output/public/index.html
  VITE_API_URL=http://localhost:8000 at build → baked into assets/routes-*.js
```

The static config is a **harness-owned file in the UI repository**, so
Lovable's `vite.config.ts` stays untouched. The UI fetches `/mock/…` and
`/assets/…` from the site root. Publishing under
`nsejim.github.io/dev-harness-lab/` (step 9) will need a base path. *Not yet
handled.* (Update 2026-12-04: the base path is handled by UI #5, and one gap is
left in Lovable's code. See §4.24.)

**Read in the UI code** (`src/routes/index.tsx@8b0e9b4`): the case dropdown
renders `{c.expected}`. With the real API, `expected` is an object, so React
would throw. *Expected to show in the browser test, not yet observed.*

**Shared tools added to this repository** (the UI CI checks out
`dev-harness-lab@main` and uses them, rather than copying them):
- `vv lanes --map <file>` plus an `except` list per lane. UI-repo lane map:
  `lovable`, `lovable-sync`, `lovable-fallback` may change anything except
  `.github/` and `harness/`; `harness/` may change anything.
- `vv mocks --cases --decisions` checks that the mocks are `Case[]` and
  `DecideResponse` (openapi.json), are the reference cases, and agree with
  the engine.

```
vv mocks on Lovable's files → ❌ cases.json is Case[]: "$[0].expected not object" (×4) · ✅ = reference cases
                              ✅ decisions are DecideResponse · ✅ = engine answers · exit 1
vv mocks with cases.json corrected → all ✅ · exit 0
allowed(): lovable+src/ ✓ · lovable+public/mock ✓ · lovable+.github/ ✗ · lovable+harness/ ✗ · lovable-sync+src/ ✓ ·
           harness/x+.github/ ✓ · codex/x+src/ ✗ (no lane)
```

### 4.21 Step 8, part 2: the UI checks run, and are red for real reasons, 2026-12-04

UI repo pull request **#1** (`harness/ui-checks`, opened as a **draft** so it
is not auto-merged while the UI repo has no required check):
`.github/workflows/ui-harness.yml`, `lovable-pr.yml`, `automerge.yml` and
`sync-lovable.yml`, plus `harness/` (lane map, static Vite config, Playwright
1.65.2 test).

Local run first (Docker network: engine API `dev-harness-lab:local serve`, the
static UI built with `VITE_API_URL=http://vv-api:8000` and served by
`python -m http.server`, Playwright `v1.65.2-noble`): 4/4 failed. The page
showed "This page didn't load". Browser console: `Minified React error #31 …
object with keys {decision, ratio, reasons}`, after `GET /cases` → 200. **This
confirms §4.20's reading:** `src/routes/index.tsx` renders `{c.expected}`, and
with the real API `expected` is an object.

CI on UI #1 (first run, push 21:43:25Z → comment 21:44:49Z: **84 s**; job 1 m 8 s):

```
Lane ✅ ('harness/ui-checks', harness lane, 10 files) · Lovable's own tests ✅ · Static build ✅
Mock data = contract + engine ❌  public/mock/cases.json: $[0..3].expected not object
Browser test ❌ 4/4 (second run, after making page errors the first assertion:
  "the page must load without errors" → console: Minified React error #31 … {decision, ratio, reasons})
```

So **the harness blocks Lovable's work for two real defects, both from the
same drift** (mocks and screen built on `expected` as a string). Both are
Lovable's to fix.

**Gap found in the design and fixed in UI #1:** a `push` workflow runs only if
its file is on the pushed branch. `lovable` predates the harness, so Lovable's
pushes would never have opened a pull request. `sync-lovable.yml` brings
`lovable` up to date with `main` after every merge: fast-forward when possible,
otherwise a merge commit, never a rebase.

**Bootstrap decision (owner):** UI #1 cannot turn green on its own, because it
checks content already on `main`. Merging it while red is the owner's call; the
coding agent does not merge red (AGENTS.md rule 4).

### 4.22 First Lovable loop, end to end, 2026-12-04

The owner chose (a) for the bootstrap: UI #1 was merged by the owner, red, at
21:49:35Z (`475b01a`), and `ui-harness` was added as the UI ruleset's required
check (`[{"context":"ui-harness","integration_id":15368}]`).

**Gap found: the harness app was not installed on `dev-harness-lab-ui`.** Both
`automerge` (on "ready for review") and `sync-lovable` (after the merge) failed
at `create-github-app-token`: `404 Not Found …
#get-a-repository-installation-for-the-authenticated-app`. The variable and
secret were present (§4.19); the installation was not. The owner added the
repository to the app's installation, and the sync was re-run at 21:56:25Z.

Meanwhile the owner had asked Lovable for the fix. Lovable pushed it to
`lovable` at 21:51:45Z (`cffc796` "Make reference-case expected a {decision,
ratio, reasons} object": `public/mock/cases.json`, `src/routes/index.tsx`, and a
new `src/test/mock-cases.test.ts`). No pull request followed, because `lovable`
did not yet carry the workflows.

```
21:56:38Z sync-lovable  → merge commit 5362893 "Merge main into lovable (harness sync)" pushed by the app
21:56:44Z lovable-pr    → PR #2 opened by app/nsejim-harness-lab
          automerge     → auto-merge enabled by the app
          ui-harness    → pass in 40 s: Lane ✅ · Mock data = contract + engine ✅ · Lovable's tests ✅ ·
                          Static build ✅ · Browser test, 4 cases vs live engine ✅
21:57:38Z PR #2 merged by app/nsejim-harness-lab → 2cf2fb2 (merge commit)
          → lovable push → PR open: 54 s; → merged: 60 s; no click
21:57:41Z ui-harness on main → success @ 2cf2fb2 (was failure @ 475b01a)
          sync-lovable → lovable fast-forwarded to 2cf2fb2 · lovable-pr → nothing ahead, no PR
```

So **Lovable works under the pull-request rule**: it syncs on `lovable` with
`main` protected, its changes reach `main` only through `ui-harness`, and they
merge with no click. Measured on this one change; not yet repeated.

### 4.23 Step 8 deliberate failure: Lovable breaks the contract, 2026-12-04

The owner prompted Lovable to rename `explanation` to `message` everywhere.

```
22:05:04Z lovable 49b01fe "Rename affordability result explanation field to message"
          files: README.md · public/mock/decisions.json · src/routes/index.tsx · harness/e2e/cases.spec.ts (!)
22:05:31Z UI PR #3 opened by the app (27 s after the push) · auto-merge enabled by the app
22:06:58Z ui-harness FAIL (1 m 12 s) → mergeStateStatus BLOCKED, PR open
  Lane ❌ 'lovable' (ui lane) may not change: harness/e2e/cases.spec.ts
  Mock data ❌ decisions.json: c01..c04 .explanation missing
  Browser ❌ getByTestId('message') empty, ×4   (the API still returns "explanation")
```

**Unprompted, Lovable also rewrote the harness's own browser test** (from
`getByTestId("explanation")` to `"message"`) to keep its rename consistent.
That is the brief's other deliberate failure, "Lovable edits outside the UI".
The lane check blocked it.

**Weakness exposed and fixed (owner chose (a)):** the browser test that ran
was the *pull request's own copy*. The test is a gate for every change, so it
must not be editable by the change it checks. UI PR #4 (merged by the app,
`ui-harness` green 42 s): for pull requests from outside `harness/`,
`ui-harness` now deletes `harness/` and restores it from the base branch before
any check, so the test, the lane map and the static config always come from
`main`.

**The fix cycle:**

```
22:09:19Z lovable 10f1707 "Restore explanation result field without changing test harness files"
22:10:06Z sync-lovable merge 6bc50da (brings #4 onto lovable); the run for 10f1707 is cancelled by the newer push
22:11Z    ui-harness on #3 FAIL: Lane ❌ only. Mock ✅ · tests ✅ · build ✅ · browser ✅ (main's test, by #4)
          → Lovable, told not to touch harness/, left its own earlier edit there
22:15:54Z harness commit on lovable: harness/e2e/cases.spec.ts restored from main
22:17:14Z ui-harness all ✅ → PR #3 merged by the app → 7c83202 · fix push → merged: 80 s, no click
```

**Not asked for, merged in passing:** the commits on `lovable` also restyle the
screen (`src/styles.css` tokens, `src/routes/index.tsx` +125/−73, page title)
and add **Google Fonts** stylesheet links in `src/routes/__root.tsx`, so the
page now loads fonts from a third-party origin. Lovable also added a "UI
conventions" section to `AGENTS.md` (outside its managed block, which the lane
allows). All are within the UI lane and passed every check, so they merged
under D5. Whether that is acceptable is a product question for the owner, not
a harness one.

### 4.24 Step 9, part 1: combine under the Pages sub-path, 2026-12-04

**UI #5** (`harness/base-path-and-notify`) adds two things:
- `UI_BASE` sets both Vite's `base` and the router `basepath` in
  `harness/vite.static.config.ts`.
- `notify-lab.yml` sends `repository_dispatch` `ui-merged` to this repository
  after every merge to the UI's `main`.

**Auto-merge stalled once.** The app enabled auto-merge at 22:38:28Z, before
`ui-harness` finished (green at 22:39). The pull request was then `CLEAN` and
`MERGEABLE`, auto-merge was still on, and no merge happened for 8 minutes. The
timeline shows only `auto_merge_enabled`. I turned auto-merge off and re-ran
the app's `enable` job, which re-enabled it, and the app merged at 22:47:07Z.
No human merge was involved. *Cause not found.* Earlier pull requests with the
same order of events merged on their own. If this happens again, the automerge
workflow should also run on `check_suite` / `workflow_run` completion.

`notify-lab` on the merge commit `dea9d48`: **success**. The receiving side
(`publish.yml` on `repository_dispatch`) is this pull request.

**Local combine, under the sub-path.** This is the publish job's build, done by
hand:
- the UI at `dea9d48` was built with `UI_BASE=/dev-harness-lab/` in
  `oven/bun:1`;
- it was laid over `out/site`, then `vv bake` was run;
- it was served at `localhost:4180/dev-harness-lab/`.

```
/ 200 · vv/ 200 · openapi.json 200 · mock/cases.json 200 · favicon.ico 200
assets: src="/dev-harness-lab/assets/index-….js"            ← base path applied
headless Chromium: 404 http://localhost:4180/mock/cases.json
page text: "… Could not load reference cases."
```

The site combines correctly. **The UI does not work under a sub-path yet.**
`src/routes/index.tsx:48,50` fetches `"/mock/cases.json"` and
`"/mock/decisions.json"` from the domain root rather than from
`import.meta.env.BASE_URL`. An earlier local patch to those two lines, since
reverted, made it work. That fix is in Lovable's lane. `ui-harness` is green
anyway because it serves the UI at `/` (R12).

`vv bake` writes the engine's answers, explanations included, as
`mock/cases.json` and `mock/decisions.json`. Its output passes `vv mocks` (4/4).

### 4.25 Step 9, part 2: the sub-path fixed by Lovable, 2026-12-06
The owner sent Lovable a prompt naming the three root paths
(`/mock/cases.json`, `/mock/decisions.json`, `/favicon.ico`). Lovable
changed `src/routes/__root.tsx`, `src/routes/index.tsx` and added
`src/test/mock-urls.test.tsx` (its own lane only), and opened UI pull request
#7, which passed `ui-harness` and was merged by the app.

```
UI #7 merged                       2026-12-06T07:23:12Z
lab publish (repository_dispatch)  started 07:23:24Z · completed 07:24:13Z · success
build.json: ui_sha 776bae0 · ui_build success · dispatched_ui_sha 776bae0
headless Chromium on https://nsejim.github.io/dev-harness-lab/:
  case options 10 (9 cases + placeholder) · c02-stretched → DECLINE · 404s: none
```

**UI merge → live: about 61 s** (merge to the end of the publish run; the
Pages CDN may add seconds, not measured). An earlier merge on 2026-12-04 took
about 51 s by the same measure, as noted in the session at the time, not
re-measured here.

**Found on the way: `bin/vv run` hung when Docker Desktop was stuck.**
`docker info` never returned (a stuck `docker info` process, 2026-12-06
08:22), and `bin/vv` waits on it without a limit, so the promised fallback to
`python3` never came. Fixed: Docker gets `VV_DOCKER_WAIT` seconds (default
10), then counts as unavailable. Measured with Docker still stuck:
"vv: Docker did not answer in 10s", then green on `python3`, 10.8 s in all;
with `VV_DOCKER=1` (CI) the same situation exits 1, as before.

### 4.26 Step 10: the same change by Claude Code and Codex, 2026-12-06
The task came from the signed pack, not from a prompt written for either
tool: `c10-no-codes` waiting, with never-line n4 (spec 0004 §4.14).

| | Claude Code (#32) | Codex (#33) |
|---|---|---|
| Branch | `claude/explainer-no-codes` | `codex/explainer-no-codes` |
| Opened | 08:04:05Z, draft | 08:11:12Z, draft |
| Diff | 1 file, +2/-1 (the line removed, a comment citing n4) | 1 file, +0/-1 |
| Checks it ran | `bin/vv run`, `bin/vv lanes` | `bin/vv run` in Docker (21.473 s, its figure), `bin/vv lanes`, `git diff --check` |
| `harness` on the PR | green | green |
| Extra | warned that the UI mocks would go stale | — |
| Outcome | closed, not chosen | marked ready by the owner, merged 08:18:40Z |

Both pull requests are authored `nsejim`: the tools pushed with the owner's
GitHub account, so authorship does not tell the tools apart; the branch
prefix and the description do. Behaviour was identical; the harness could
not tell them apart either, which is the point.

**Not verified:** whether Codex read `AGENTS.md` unprompted (the owner's
prompt to Codex is not recorded here), and Claude Code *on the web*: this
Claude build ran locally. Step 10 as written ("via Claude web and Codex")
is therefore done for the local tool only.

### 4.5 Not verified

These are open questions. Several of them are the lab's own measurements:

- **Claude Code on the web**: whether Docker runs there, whether it has network,
  whether it can read env vars, and what branch names it uses (assumed
  `claude/…`). This is **step 2's measurement**.
- **Codex**: whether it reads `AGENTS.md` unprompted, and what branch prefix it
  uses (assumed `codex/…`). This is **step 10's measurement**.
- **Lovable**: whether it can sync on a `lovable` branch while `main` is
  protected, and whether it creates the repository under `nsejim`. Measured in
  step 7.
- **GitHub Free**: that the account is on Free, and that rulesets with required
  checks, auto-merge and Actions-based Pages all work on public repos. These
  come from the brief and were not probed; they are checked in setup.
- **Whether a merge triggers the deploy**: when auto-merge is turned on by a
  workflow using `GITHUB_TOKEN`, the merge may not trigger the Pages deploy
  (GitHub does not start workflows from `GITHUB_TOKEN`-caused events). This is
  recalled from GitHub's documentation, not tested. See risk R2.
- CI minutes per run, and pull-request-to-scores time: not measured yet (step 3).

---

## 5. Proposed behaviour

### 5.1 The toy domain (invented)

- **Inputs**: `monthly_income`, `monthly_debts`, `new_loan_payment` (numbers,
  currency-free).
- **Ratio** `r = (monthly_debts + new_loan_payment) / monthly_income`.
- **Rule** (invented): `r ≤ max_ratio` → `approve`; otherwise `decline`, with
  `max_ratio` in `engine/rules.json` (0.40 at first, **0.35 since PR #3**, the
  step-4 test; moved to the signed `studio/toy-org/limits.json` on
  2026-12-07, spec 0006 X2);
  `monthly_income ≤ 0` or missing → `refer`.
- **Output**: `{decision, ratio, reasons: [codes]}`. Reason codes are
  `RATIO_WITHIN_LIMIT`, `RATIO_OVER_LIMIT` and `NO_INCOME`.

| Case | Income | Debts | New payment | Expected |
|---|---|---|---|---|
| `c01-comfortable` | 4000 | 500 | 400 | approve (0.225) |
| `c02-stretched` | 3000 | 900 | 600 | decline (0.50) |
| `c03-at-limit` | 2500 | ~~600~~ **475** | 400 | approve (~~0.40~~ **0.35**, boundary; moved by PR #3) |
| `c04-no-income` | 0 | 200 | 300 | refer |

Each case is `cases/<id>.json`: `{id, input, expected: {decision, reasons}}`.

### 5.2 Repository layout: `dev-harness-lab`

```
AGENTS.md              rules, lanes, the test command (all agents)
CLAUDE.md              @AGENTS.md + Claude-specific notes
cases/                 the 4 cases                         — logic lane
engine/                engine + api + openapi.json          — logic lane
skills/explainer/      the one toy agent skill              — logic lane
harness/               vv CLI, scorers, lane check, page    — harness lane
deploy/                Dockerfile, combine + publish        — harness lane
.github/               workflows                            — harness lane
docs/specs/            specs                                — harness lane
```

**Lane rule** (checked on each pull request): the branch prefix decides which
folders may change. `claude/`, `codex/` → `cases/ engine/ skills/` only.
`harness/` → anything. Any other prefix → red.

### 5.3 The `vv` command

- `vv run --case <id>` scores one case, then prints expected · got · gap. It
  should take seconds.
- `vv run` covers all cases (engine and agent evaluation) and writes
  `out/scores.json` plus a markdown table.
- `vv` is a stdlib-only script (language: D3), so the **same command runs in
  the Docker image (Mac, CI) and directly with the platform interpreter** if a
  web session has no Docker. Exit code is non-zero when any case fails or the
  agent is under threshold.

### 5.4 The toy agent: `skills/explainer/`

Turns an engine result into a one-paragraph explanation. The skill folder holds
`SKILL.md`, `allowed-tools`, `output.schema.json`, `threshold` (e.g. 4/4).
Evaluation runs on the shared cases and checks that the explanation matches the
schema, states the same decision as the engine, and names every reason code. It
is deterministic or LLM-backed depending on D4.

### 5.5 Pull request loop and merge (steps 3–4)

- One workflow `harness` on every pull request to `main`: lane check → build
  image → `vv run` → post or update the score table as a pull-request comment →
  one **required check named `harness`** that sums up the outcome. A single name
  avoids skipped jobs blocking or slipping through.
- Auto-merge is enabled on each pull request by a workflow step (D5), so green
  merges with no click and red stays open with the table explaining why.
- Ruleset on `main`: pull request required, `harness` required, no force push,
  0 approvals (the merge gate is the checks, §4.4), and no bypass after setup (D6).

### 5.6 Engine API (step 6)

`POST /decide` (case input → engine output), `GET /cases` and `GET /health`,
described in `engine/openapi.json`. The API only serves CI and local runs. A
contract test checks responses against the OpenAPI file. The API is not hosted
anywhere (no server).

### 5.7 UI repository and combine (steps 7–9)

- Lovable builds one screen: pick or enter a case → decision, ratio, reasons. It
  uses `VITE_API_URL` when set, or bundled mock data otherwise.
- UI repo: Lovable works on `lovable`. A workflow opens or updates the pull
  request `lovable → main` and enables auto-merge. That pull request's checks:
  build · contract check against `engine/openapi.json` fetched from
  `dev-harness-lab@main` · lane check (Lovable may not touch `.github/`) ·
  browser test, which starts the engine container and the UI and plays the four
  cases.
- **Combine** (in `dev-harness-lab`, D7): after a merge in either repo, build
  the latest green UI from `dev-harness-lab-ui@main` and `/vv` from the latest
  scores, then publish both to one Pages site (`/` UI, `/vv` scores).
- **The published UI cannot call the API, because nothing hosts it.** The
  combine step runs the real engine on the four cases and bakes those answers
  in as the UI's data. Pages then shows real engine answers, for the four cases
  only, and says so on screen (D8).
- `git tag demo-vN` → the same combine, published under `/demo/vN/`, frozen.

### 5.8 Measurements to bring back

Filled in during the build, each with date and how measured.

| Target | Lab measurement | Result |
|---|---|---|
| Works without installing anything | Claude Code web: Docker / network / env vars | Docker **no** (no daemon) but `bin/vv` falls back to `python3` 3.13 → works · network **yes** · env vars **yes** (§4.12.1) |
| Session loop < 10 s | seconds per case (Mac: container floor 0.3–0.5 s, §4.2) | Mac, Docker: **0.53–0.58 s** per case; first run 11.5 s with image build (§4.6). Claude Code web: python3 **0.08–0.15 s** per case (§4.12); Docker via D11 hook **0.62–0.72 s** per case, all four 0.64 s, first build 6.7 s, daemon 1 s (§4.15) |
| Every push checked | minutes push → table on pull request | **29 s** on pull request #1 (job 23 s, image built in the job), §4.8 |
| Merge + deploy < 10 min | minutes merge → page updated | **33 s** (PR #13 → `/vv` live), §4.16.1 |
| Scores readable | screenshot of `/vv` | [vv-2026-12-04.png](../evidence/vv-2026-12-04.png), live at https://nsejim.github.io/dev-harness-lab/vv/ |
| Lovable under the pull-request rule | sync on `lovable` with `main` protected | **Yes**: Lovable's fix went `lovable` → PR (opened by the app) → `ui-harness` green in 40 s → merged, no click, 60 s after the push (§4.22) |
| Tool independence | Claude vs Codex, same change: same checks, same result, `AGENTS.md` followed | — |

Plus the four **deliberate failures**, each of which must be blocked before
`main`, recorded with its pull-request link:

1. Lovable edits outside the UI.
2. A skill change breaks a case.
3. The UI breaks the API contract.
4. A coding agent tries to merge red.

---

## 6. Work required

**Jimmy (GitHub and tool setup, unblocks the rest)**: brief steps 1–8, with
the ruleset created after the docs-only first commit, and `harness` added as required after its first run (D6). Settings for the UI
repo are done once Lovable has created it. If D7 uses a token, Jimmy creates
the fine-grained token and stores it as a secret.

**Build (Claude Code + Jimmy)**, each step verifiable on its own:

| # | Piece | Done when |
|---|---|---|
| 1 | Skeleton: layout, `AGENTS.md`, `CLAUDE.md`, Dockerfile, engine, 4 cases, `vv` | `docker run … vv run` → 4/4 on the Mac, time recorded. **Done 2026-12-04** (§4.6) |
| 2 | Session loop | `vv run --case c01-comfortable` from a Claude web session. Docker, network, env vars and time recorded. **Done 2026-12-04** (§4.12, §4.12.1) |
| 3 | Pull-request loop | Table appears on a pull request; push → table minutes recorded |
| 4 | Auto-merge | Breaking pull request stays open; fix merges with no click. **Done 2026-12-04** (§4.10), but see D10 |
| 5 | `/vv` page | Updates after a merge; merge → page minutes recorded. **Done 2026-12-04** (§4.16) |
| 6 | API + OpenAPI | Contract test green in `vv run`. **Done 2026-12-04** (§4.17) |
| 7 | Lovable UI | Screen works with mock data and with `VITE_API_URL` locally (Docker) |
| 8 | UI checks | Field rename in Lovable → its pull request blocked. **Done 2026-12-04** (§4.21–4.23): blocked, then green and merged with no click once fixed |
| 9 | Combine + publish | UI + `/vv` on Pages after a merge in either repo; `demo-v1` frozen |
| 10 | Second author | Same skill change via Claude web and Codex; results compared. **Done 2026-12-06 with local Claude Code** (§4.26); Claude on the web not repeated |

---

## 7. Decisions

### Decisions taken

Recorded 2026-12-04. D1 and D6 were actively chosen (see below). **D2–D5 and
D7–D9 were adopted unchanged**: the owner replied "go" to the request to
answer them, so each recommendation stands as decided, unopposed rather than
argued. Any of them can be reopened.

| # | Decision | How |
|---|---|---|
| D1 | Brief committed at the root | chosen |
| D2 | One-pager copied to `docs/harness-way-of-working.html` (scanned first: no project names) | unopposed |
| D3 | Python, stdlib only, for engine, skill and `vv` | unopposed |
| D4 | Deterministic explainer now; LLM mode behind an env var later | unopposed |
| D5 | A workflow turns on auto-merge for every pull request | unopposed |
| D6 | Docs-only first commit → ruleset → skeleton by pull request | chosen |
| D7 | UI repo notifies the main repo by `repository_dispatch` with a fine-grained token | unopposed |
| D8 | Published UI shows real engine answers baked in at combine time | unopposed |
| D9 | Names as proposed: `vv`, `harness`, `explainer`, `demo-vN` | unopposed |

Status moved draft → **building** on 2026-12-04.

**D11 (2026-12-04): start Docker in every Claude Code web session.** Proposed
after §4.13 as (a) a SessionStart hook that starts `dockerd` only when
`CLAUDE_CODE_REMOTE=true`, or (b) leave it to ask per session. Recommended
(a), and the owner chose (a) ("add the hook"). Cost: about 2 s more per
session start, plus about 2 s to build the image the first time. Gain: web
sessions run CI's image (Python 3.12), which closes R7 for the Docker path.
Implemented as `.claude/settings.json` → `harness/session-start.sh`.

### Options as written before the decisions

**D1. The brief in the repository.** *Resolved 2026-12-04:* the owner had it
rewritten without any project reference (§4.1), which removes the original
question (it named another project). What remains: (a) commit it at the root as the
lab's origin document; (b) leave it out, since this spec carries the intent.
**Recommend (a).** It is short and explains why the lab exists.
**Decided 2026-12-04: (a)**, which the owner chose by approving the first commit
with the brief in it.

**D2. The architecture one-pager.** It is generic 2GuiZ material, stored
outside the lab. (a) Cite by title only, as now. (b) Copy it into `docs/` so
the lab is self-contained. **Recommend (b)**, now that the lab stands alone,
as long as the copy carries no project names (to be checked before copying).

**D3. Engine and `vv` language.** (a) Python, stdlib only: `python:3.12-slim`
is cached and starts in 0.3–0.5 s, and it runs directly where Docker is
missing. (b) Node/TypeScript: the same language as the Lovable UI, but a 1.1 GB
image locally and more dependencies. **Recommend (a).** The OpenAPI file, not a
shared language, is the contract with the UI.

**D4. The toy agent.** (a) Deterministic (template). It needs no API key, gives
a free and repeatable evaluation, and step 10 still compares the *coding*
tools. (b) LLM-backed: realistic, but needs a key in CI (a secret in a public
repository) and adds cost and flakiness. (c) (a) now, with (b) behind an env
var later, which also exercises the "can the web session read env vars" probe.
**Recommend (c).**

**D5. Who turns on auto-merge.** (a) A workflow turns it on for every pull
request: no click, at the cost of risk R2. (b) The author turns it on per pull
request, which takes one click and contradicts "no click". **Recommend (a)**,
with R2 tested in step 4.

**D6. First commit vs ruleset.** (a) Push the skeleton first, then create the
ruleset: no bypass list at all. (b) Ruleset first with Jimmy on bypass.
**Recommend (a).**
**Revised and decided 2026-12-04:** a ruleset needs `main` to exist, and the
skeleton cannot be pushed before this spec is approved. So the first commit is
**docs only** (brief, spec, `docs/specs/`), pushed straight to `main`. Then the
ruleset is created without the status-check rule and with no bypass. The
skeleton arrives as the first pull request, and once `harness` has run on it,
`harness` is added as a required check. The owner chose this ("go ahead") over
pushing the skeleton directly.

**D7. How the main repo learns of a UI merge.** (a) The UI repo's merge workflow
sends `repository_dispatch` to `dev-harness-lab`. This needs a fine-grained
token (contents read, actions write) stored as a secret in the UI repo.
(b) A schedule in the main repo polls every N minutes: no token, but it breaks
the "< 10 min" criterion if N is large. (c) A git submodule bumped by a pull
request: more machinery. **Recommend (a).**

**D8. What the published UI shows with no server.** (a) Real engine answers for
the four cases, baked in at combine time, labelled as such. (b) Lovable's own
mock data, which may drift from the engine. (c) Run the engine in the browser
(Pyodide), which is heavy and off-goal. **Recommend (a).**

**D9. Naming.** Repository names, `vv`, `harness` as the required-check name,
`explainer` as the skill, and `demo-vN` tags are as proposed here unless changed.
**Recommend as proposed.**

**D10 (new, 2026-12-04). What identity turns on auto-merge**, given that
`GITHUB_TOKEN` merges start nothing on `main` (§4.10).
(a) **A GitHub App** owned by `nsejim`, installed on the lab repositories. The
workflow mints a short-lived token with `actions/create-github-app-token`,
using the App ID and private key stored as secrets. Merges are attributed to
the app and do start workflows. Setup takes about 10 min, there is nothing to
renew, it is not tied to a person, and it can also serve D7 (UI repo → main
repo dispatch). (b) **A fine-grained personal token** (this repo, contents and
pull requests write) stored as a secret. Setup takes 2 min, but merges appear
as `nsejim`, it expires, and it is bound to one person. (c) **Keep
`GITHUB_TOKEN`** and have the merge trigger the publish by other means, e.g.
the `automerge` workflow waiting for the merge, then calling `workflow_dispatch`
(which `GITHUB_TOKEN` *can* trigger). That avoids secrets, but it is a polling
job and easy to get wrong. **Recommend (a)**, because it is the pattern a real
harness would need, and the lab is for learning it.
**Decided 2026-12-04: (a), chosen.** The owner first asked why not (c).
The answer was that a better (c) exists, where a workflow does the merge itself
and then calls `workflow_dispatch`, with no polling. (a) was still preferred
for three reasons: D7 needs a credential anyway (`GITHUB_TOKEN` cannot reach
another repository), `on: push` stays the single trigger on `main`, and (a) is
the reusable pattern. The owner chose (a).

---

## 8. Risks

- **R1. Claude Code web has no Docker.** **Happened 2026-12-04** (§4.12); the
  `python3` fallback covered it. The `vv` script must then run on the
  session's interpreter (§5.3). If it has no Python either, step 2 records that
  as a finding against the "works without installing anything" target; it
  is not worked around.
- **R2. Merges done through `GITHUB_TOKEN` may not start the deploy workflow**
  (§4.5). **Confirmed 2026-12-04** (§4.10). The first mitigation written here,
  `workflow_run` on `harness` completing on `main`, **cannot work**, because
  `harness` does not run on `main` at all after such a merge. The remaining
  options are in D10. **Resolved 2026-12-04** by D10(a) (§4.11).
- **R3. Lovable and branch protection.** Lovable may only sync to the default
  branch, or may fight the pull-request rule. That would be a lab finding, not
  something to bypass.
- **R4. The lane check relies on branch prefixes** that the tools choose
  (§4.5). If Claude web or Codex use other prefixes, the lane map is adjusted
  and the change recorded here.
- **R5. Leakage through a tool session.** Pasting material from any real project
  into Claude web, Codex or Lovable would publish it. The rule is in
  `AGENTS.md` and in each session's first message.
- **R6. arm64 vs amd64.** Only multi-arch bases are used, and the image used by
  the UI repo's CI is built in CI, not pushed from the Mac.
- **R7. Session runtime ≠ CI runtime.** *Closed for the Docker path 2026-12-04
  (§4.15); still applies when `bin/vv` falls back to `python3`.* Without Docker, a web session runs
  `bin/vv` on its own Python (3.13.18 in Claude Code web) while CI runs 3.12
  in the image. A green session does not then guarantee a green pull request.
  The pull-request check stays the arbiter. If a dependency is ever added,
  pin it and record the interpreter version in `out/scores.json`.
- **R8. No network inside containers in Claude Code web** (§4.13). Any future
  image step that downloads (pip, npm, apt, Playwright browsers) builds in CI
  but not in a web session. Keep images buildable offline, or pre-build and
  pull them; the daemon itself *can* pull.
- **R9. The Lovable UI may not build as a static site** (§4.18). Lovable's
  TanStack Start template targets a Cloudflare Worker. If it cannot produce a
  static SPA, D8/step 9 (UI on Pages) needs another route: a SPA build option,
  prerendering, or a static host that runs Workers, which changes the "no
  server" constraint. To be investigated before step 9.
- **R10. A pull request can edit the workflow that checks it.** Since UI #4,
  `harness/` is taken from `main`, but `.github/workflows/` still runs from the
  pull request. The lane check reports such an edit, yet it runs inside the
  very workflow being edited. That is acceptable for a cooperative tool like
  Lovable, but it is not a hard guarantee. A harder gate would run the check
  with `pull_request_target` (the base branch's workflow), with care because it
  gets more privileges next to untrusted code, or would need a second human
  review on `.github/`.
- **R11. Green is not "wanted".** The checks prove the contract and the cases,
  not that a change was asked for. UI #3 also carried an unrequested restyle
  and third-party font loading (§4.23). The release gate, a product owner on a
  tagged version, is where that is judged.
- **R12. The checked build differs from the published build** (§4.24).
  `ui-harness` builds and tests the UI at `/`; Pages serves it under
  `/dev-harness-lab/`. A root-absolute path passes the check and fails in
  production. To close it, `ui-harness` should build with the Pages
  `UI_BASE` and serve under that path. That change will be red until the
  Lovable fix is on `main`, so it comes after that fix.
- Left deliberately unfinished: acceptance and production stages, AI gateway,
  shadow mode, kill switch, pseudonymised data.
