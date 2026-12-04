# Dev harness lab — brief for a new Claude session

*Written 4 Dec 2026; revised the same day to make the lab a standalone self-training exercise, tied to no project. Drop this file in the lab folder and ask the new session to read it first.*

## Goal

Learn, by building it once on a toy example, the development architecture in `2GuiZ-Harness-Way-of-Working.pdf`:
any agentic tool pushes to its own branch, the harness runs the same checks whoever wrote the change, combines what passed and deploys it.
The lab is self-training, independent of any project: it should produce real numbers against the targets below, so the architecture can later be applied anywhere with known costs and limits.

Jimmy plays the product owner with Claude Code on the web, ChatGPT (Codex) and Lovable.

## Hard constraints

- **Toy content only.** An invented "loan affordability" engine: one ratio, one threshold rule, 4 invented cases. Nothing from any real project or organisation, no real credit rules or data, anywhere: repository, sessions, ChatGPT, Lovable.
- **Public repositories** under `nsejim` (fake content, so public is fine and gives required checks, auto-merge and Pages on the Free plan).
- **Spec first**: `docs/specs/0001-dev-harness-lab.md` (intent · constraints · evidence) before any code, using the `spec` skill.
- **Nothing installed on the Mac**: Docker for everything local.
- Commit and push only when Jimmy asks.

## Architecture to build

| Lane | Repository · branch | Tool | Checks on its pull request |
|---|---|---|---|
| Engine, rules, cases | `dev-harness-lab` · `claude/…`, `codex/…` | Claude Code web, ChatGPT Codex | All cases scored, lane folders respected |
| Agent skill (one toy agent) | `dev-harness-lab` · same | Same | Agent evaluation on the cases |
| UI | `dev-harness-lab-ui` (created by Lovable) · `lovable` | Lovable | Build, API contract, browser test on the same cases |
| Harness | `dev-harness-lab` · `harness/`, `deploy/`, `.github/` | Jimmy + Claude | All of the above |

Contracts: `AGENTS.md` (read by Codex) + `CLAUDE.md` that imports it; the engine's OpenAPI; one folder per agent skill; one `cases/` folder used by engine, agent and UI checks.
Commands: `vv run --case <id>` (one case, seconds) and `vv run` (all cases); the same command runs in a session and in CI.
"Dev" for the lab = GitHub Pages (scores page `/vv` + the UI). A frozen tag stands in for acceptance. No server, no production.

## Steps and what each must show

1. **Spec + skeleton**: repository structure, `AGENTS.md`, `CLAUDE.md`, Docker image, toy engine, 4 cases.
2. **Session loop**: `vv run --case X` from a Claude Code **web** session. Record: does Docker run there, does it have network, can it read env vars, time per case.
3. **Pull request loop**: GitHub Actions runs all cases and posts the score table on the pull request.
4. **Auto-merge**: required check + auto-merge when green. Test: a change that breaks a case is blocked; the fix merges with no click.
5. **`/vv` page**: published on every merge (expected · got · gap per case).
6. **Engine API** + OpenAPI contract.
7. **Lovable UI** on the `lovable` branch: one screen (enter a case → decision + reasons), mock data when no API, real API via `VITE_API_URL`.
8. **UI checks**: CI starts API + UI and runs a browser test on the same cases. Test: break a field in Lovable → merge blocked.
9. **Combine + publish**: UI and `/vv` on Pages after each merge; a version tag freezes a "demo" copy.
10. **Second author**: the same skill change made once from Claude web, once from ChatGPT Codex. Same checks, same result? Does Codex follow `AGENTS.md`?

Deliberate failures to watch (each must be blocked before `main`): Lovable edits outside the UI, a skill breaks a case, the UI breaks the API contract, a coding agent tries to merge red.

## Measurements to bring back

| Target | Lab measurement |
|---|---|
| Works without installing anything | Claude Code web: Docker / network / env vars yes or no |
| Session loop < 10 s | Seconds per deterministic case |
| Every push checked | Minutes from push to scores on the pull request |
| Merge + deploy < 10 min | Minutes from merge to the page updated |
| Scores readable | Screenshot of `/vv` |
| Lovable under the pull-request rule | Does sync work on `lovable` with `main` protected? |
| Tool independence | Claude vs Codex on the same change |

## GitHub setup (Jimmy)

1. Create the public repo `nsejim/dev-harness-lab` (empty, with README).
2. Settings → General → Pull requests: tick **Allow auto-merge** and **Automatically delete head branches**.
3. Settings → Rules → Rulesets → new branch ruleset on `main`: require a pull request, require status checks (add the CI check once it has run once), block force pushes. Add yourself to the bypass list only if needed for the first commit.
4. Settings → Actions → General: workflow permissions **Read and write**, allow Actions to create pull requests.
5. Settings → Pages: source **GitHub Actions**.
6. Claude Code on the web: give its GitHub app access to `dev-harness-lab`.
7. ChatGPT Codex: connect GitHub and give it the same repository.
8. Lovable: create a project, connect GitHub (it creates `dev-harness-lab-ui`), then switch Lovable's branch to a new `lovable` branch; apply steps 2–5 to that repo too.
