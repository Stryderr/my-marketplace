# Tracker choice and the feature optimization gate: design

Status: draft for approval, 2026-12-21. Applies to `plugins/product-delivery-claude` (source of truth) and the generated `product-delivery-copilot` package.

## Intent and why

Ian wants the team's record of work to live where his real projects are managed. At the start of a project he chooses where stories and bugs live. Azure DevOps (ADO) is one option. If he picks it, the team asks for the ADO URL, and from then on every story, bug and status change is written there, so nothing about the work exists only in agent files.

He also wants the end of a feature to have a quality gate. Today a story goes build, test, security, review, verify, accept, then a pull request. Ian's intended lifecycle is: build and test loop until the acceptance criteria are met, then an optimizer checks the finished feature, then it ships. If the optimizer passes it, the pull request opens. If not, the optimizer comments and files bugs, and the work loops back through build and test.

## Goals

- A kickoff decision, "where stories, bugs and docs live", with two options: local `.agents/` files (today's behavior) or ADO.
- With ADO chosen, ADO owns stories and bugs. Agents read and write them there, including create, update, comments, links, and moves between board columns. Mira is told of every new task.
- One place defines how the tracker is used, so agent files don't each carry their own commands.
- An explicit build ↔ test loop in `feature`, which repeats until every acceptance criterion passes.
- An optimization gate that runs once per feature, on the combined work, before any pull request to main.

## Non-goals

- No playbook system. The existing `feature`, `bug`, `plan` and `release` workflows already cover Ian's example lifecycle, apart from the two gaps above. Ian agreed: if existing workflows do it, don't change them.
- No change to `bug`, `incident`, `release` flow beyond swapping where records are read and written.
- No other trackers (Jira, GitHub Issues). The mode list can grow later.
- No ADO wiki for design docs (see my calls).

## Anti-goals

- Agents must never need a secret in a repo file, a log, or a comms file.
- No fork of the workflows per tracker. Local mode and ADO mode follow the same steps.
- Nothing reaches `main` without the gate having passed. The human still merges.

## Constraints

- The Copilot package is generated from the Claude source by `scripts/sync-product-delivery.mjs`; any new file must flow through it and pass `--check` and the three tests in `tests/`.
- Agents can only commit on non-main branches, and `git-guard.sh` blocks only `main` and `master`. Merging story branches into a `feature/<id>` branch is already allowed, so no hook change is needed.
- Only the human merges pull requests (hook-enforced), and that stays.

## Approaches considered

**Where the gate sits (decided: A).**
- **A. Feature branch.** Stories keep `story/<id>` branches and Vera's per-story verification and acceptance. Accepted stories merge into `feature/<id>`. When the last story is in, Optimus reviews the whole feature diff. Pass: Mira opens one pull request, `feature/<id>` to `main`. Fail: comments and bugs go back through build and test, then the gate runs again. Chosen: it matches Ian's loop and nothing reaches `main` before the gate.
- B. Keep per-story pull requests and gate after the last merge. Rejected: the code is already on `main` when problems are found.
- C. Hold every story's pull request open and gate the combined diff. Rejected: stacked pull requests conflict.

**How ADO is wired in (my call).**
- **One shared `tracker` section** in `shared/product-delivery-reference.md`, with two modes, which every workflow and agent follows. Chosen: one place for commands and the column mapping.
- Per-agent commands. Rejected: about 25 files to keep in step.
- An ADO MCP server. Not chosen: it needs separate wiring per platform. The `az boards` CLI works the same in Claude Code and Copilot CLI.

## Design

### 1. The tracker decision at kickoff

Pam's row in the "Project decisions" table gains: where stories, bugs and docs live. Options:

- **Local** (default): `.agents/plan.md` and `.agents/bugs.md`, as today.
- **Azure DevOps**: Mira asks for the organization URL and project name, then runs the setup below.

The answer goes in a new `## Tracker` section of `.agents/README.md`: mode, and for ADO the organization URL, project, area path, and the status mapping. Every agent reads it at the start of work.

### 2. ADO setup (when chosen)

1. Check the `az` CLI and its `azure-devops` extension are installed. If not, tell the human the exact install command and wait.
2. Authentication uses a personal access token in the `AZURE_DEVOPS_EXT_PAT` environment variable. The token is never written to a file, a log, or a comms entry. If it's missing, Mira tells the human how to set it and stops.
3. Verify access by listing the project's work item types and board columns.
4. Detect the process template from the work item types: story type is User Story (Agile), Product Backlog Item (Scrum), or Issue (Basic). Show the human what was detected and confirm.
5. Pam proposes a mapping from our statuses to the board's columns: ready, building, testing, in optimization, accepted, done. The human approves it once. It's recorded in the Tracker section.

### 3. What gets written to ADO

| Event | ADO action |
| --- | --- |
| A feature is defined | Create a Feature work item |
| Pam writes a story | Create the story as a child of the feature, with acceptance criteria and points |
| A story changes state | Move the card to the mapped column |
| An agent hands off, or Vera records a result | Add a comment with the summary and a link to the file in `.agents/` |
| Terry, Eric, Seth or Optimus find a bug | Create a Bug linked to the story, with severity and repro steps |
| A bug is fixed or verified | Update state and comment |
| Mira is told of new work | The bug or task is created before Mira is told, so Mira routes by ID |

Security bugs follow the existing rule. In a public repo or a shared ADO project, only the ID and severity go in the tracker. Seth keeps the details in the gitignored local file.

### 4. Workflow changes

- **`plan`**: Pam reads and writes the story in the tracker. Planning notes go in as comments, and the story's column moves to "ready".
- **`feature`**:
  - Step 2: stories are created in the tracker.
  - Step 4: create `feature/<id>` from main, and a `story/<id>` branch from it for each story.
  - Steps 7 and 8 become a loop: builders build and Terry (and Eric if user-facing) test. Failures become bugs in the tracker, Mira routes them to the owner, and the loop repeats until every acceptance criterion passes. Terry's evidence goes on the story.
  - Steps 9 to 13 (security, code review, accessibility, verify, accept) are unchanged and run per story.
  - Each accepted story merges into `feature/<id>`.
  - New step before finish, **Optimization gate**: when all stories are accepted, Optimus reviews the combined diff for duplication, dead code, tangled logic and measured performance, to the targets in `.agents/optimization.md`. The behavior must not change, and the tests stay green. Pass: Optimus comments on the feature and records the result. Fail: Optimus comments on the affected stories and files Bugs for each problem. They loop through build and test, then the gate runs again. Optimus does not fix the problems in the gate step.
  - Finish: Tress writes docs and the CHANGELOG, and Mira opens a single pull request from `feature/<id>` to `main`, with Vera's records and the gate result linked.
- **`bug`**: reads and writes the tracker in ADO mode. No gate. Fix branches still come from main.
- **`release`, `incident`, `status`, `retro`, `wrap-up`**: read from the tracker in ADO mode, in place of `plan.md` and `bugs.md`.
- **Reference file**: the working-rule text "Mira opens the pull request once Vera passes" becomes "once Vera passes and, for a feature, the optimization gate passes".

### 5. What stays in `.agents/` in ADO mode

Specs, architecture, decisions, security, verification records, optimization results, and the log. The tracker holds work items and the conversation about them, with links into those files. `plan.md` and `bugs.md` become one-line pointers to the tracker (kept so existing references don't break).

### 6. Failure behavior

If an ADO call fails (auth, network, permission, unknown column), the agent stops, records the failed action in its comms file, and Mira tells the human. The agents don't fall back to writing local files silently, because that would hide the drift.

### 7. Tests

`tests/product-delivery-claude.test.mjs` already checks the package's structure. Add checks that the reference file contains the tracker section, that `kickoff` offers the choice, and that `feature` includes the gate step. Run `sync-product-delivery.mjs --check` to confirm the Copilot package is in step.

## Left to the builder

- The exact `az boards` commands and the wording of the comments.
- How agents find a story's ID from a branch name.
- The layout of the Tracker section.
- Which existing files get a one-line pointer rather than a rewrite.

## My calls (flagged for review)

1. ADO access uses the `az boards` CLI and a PAT in an environment variable, not an MCP server.
2. In ADO mode, design docs stay in the repo, and the tracker links to them. The ADO wiki is not used.
3. The gate is feature-only. `bug` does not get it.
4. Bug fixes still branch from `main` and open their own pull request.
5. A failed ADO call stops the work, and nothing falls back silently to local files.
6. The story work item type follows the project's process template, detected at kickoff and confirmed by the human.
