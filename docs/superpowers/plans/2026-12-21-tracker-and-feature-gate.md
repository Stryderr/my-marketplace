# Tracker Choice and Feature Optimization Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let a project choose, at kickoff, between local `.agents/` files and Azure DevOps for stories and bugs, and make `feature` run an explicit build ↔ test loop and a once-per-feature Optimus gate before the pull request.

**Architecture:** All tracker behavior lives in one new `tracker` skill with two modes (local, ADO). The shared reference gets a short rule pointing at it, because the shared block is copied into every agent and is capped at 9000 bytes. Workflow skills (`plan`, `bug`, `status`, `retro`, `incident`, `release`) point at the tracker skill instead of `plan.md` and `bugs.md`. `feature` gains a feature branch, an explicit loop, and the gate.

**Tech Stack:** Markdown skills and agents, Node `node:test` tests, `scripts/sync-product-delivery.mjs` to generate the Copilot package. The Claude package is the source of truth.

**Spec:** `docs/superpowers/specs/2026-12-21-tracker-and-feature-gate-design.md`

## Global Constraints

- The shared block `plugins/product-delivery-claude/shared/product-delivery-reference.md` stays under 9000 bytes (currently 7979). The tracker rule there is at most 600 bytes.
- Never write the word "squad" in new text; the sync script rewrites it.
- Edit only `plugins/product-delivery-claude/**` and `tests/`; then regenerate the Copilot package with `node scripts/sync-product-delivery.mjs`. Never hand-edit `plugins/product-delivery-copilot/`.
- Every skill's `name:` equals its folder name, and its `description:` is at least 40 characters.
- ADO access is via the `az boards` CLI and the `AZURE_DEVOPS_EXT_PAT` environment variable. The token is never written to a file, a log, or a comms entry.
- Only the human merges pull requests. No hook changes are needed.
- `bug` gets no optimization gate. Bug fixes branch from `main`.
- On this Windows checkout `node scripts/sync-product-delivery.mjs --check` already fails on line endings (autocrlf). Judge sync success by `git diff --stat` showing only intended files, and by CI on Linux.
- Run tests with `node --test tests`. They pass (26) before starting.

## Review Focus

- **Missing PAT:** the setup stops, tells the human how to set it, and never echoes a token.
- **Failed ADO call:** the agent stops and reports. It does not write local files as a fallback.
- **Security bugs:** in a public repo or shared ADO project only the ID and severity go in the tracker.
- **Endless loop:** after 3 failed gate rounds, or 3 failed build ↔ test rounds on one story, Mira escalates to the human. (My addition; flagged in the hand-off.)
- **No Tracker section:** a project whose `.agents/README.md` has none is in local mode, so existing projects keep working.

---

### Task 1: The `tracker` skill and its shared-block rule

**Files:**
- Create: `plugins/product-delivery-claude/skills/tracker/SKILL.md`
- Modify: `plugins/product-delivery-claude/shared/product-delivery-reference.md` (Working rules, after rule 4)
- Modify: `tests/product-delivery-claude.test.mjs` (append)

**Interfaces:**
- Produces: the skill name `tracker` and the `## Tracker` section in `.agents/README.md` with fields `Mode`, `Organization URL`, `Project`, `Area path`, `Story type`, `Status mapping`. Later tasks refer to "the tracker skill" and "the Tracker section".

- [ ] **Step 1: Write the failing tests**

```js
test('tracker skill defines both modes, the ADO rules, and the safety rules', () => {
  const text = readFileSync(path.join(root, 'skills/tracker/SKILL.md'), 'utf8');
  for (const phrase of ['Local mode', 'Azure DevOps mode', 'AZURE_DEVOPS_EXT_PAT', 'az boards', 'Never write the token',
    'Stop and tell Mira', 'ID and severity only', 'No Tracker section means local mode', 'Status mapping', 'Story type']) {
    assert.ok(text.includes(phrase), `tracker skill is missing: ${phrase}`);
  }
  for (const event of ['Create a Feature', 'Create the story', 'Move the card', 'Add a comment', 'Create a Bug']) {
    assert.ok(text.includes(event), `tracker skill does not cover: ${event}`);
  }
});

test('the shared block points at the tracker skill and stays within budget', () => {
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  assert.match(reference, /Tracker section/);
  assert.match(reference, /`tracker` skill/);
  assert.ok(reference.length < 9000, `shared block is ${reference.length} bytes`);
});
```

- [ ] **Step 2: Run to verify they fail**

Run: `node --test tests/product-delivery-claude.test.mjs`
Expected: the two new tests FAIL (file missing / no match); the rest pass.

- [ ] **Step 3: Write `skills/tracker/SKILL.md`**

Frontmatter: `name: tracker`; description at least 40 characters saying it governs where stories and bugs are read and written, local files or Azure DevOps, and that it's used by every workflow that touches stories, bugs or status. Follow the layout of `skills/standards/SKILL.md`, including the "This workflow belongs to Mira" paragraph. Sections, with the exact phrases the test checks:
  1. **Which mode.** Read the `## Tracker` section of `.agents/README.md`. "No Tracker section means local mode."
  2. **Local mode.** Stories and milestones in `.agents/plan.md`, bugs in `.agents/bugs.md`, as the owners' agent files describe.
  3. **Azure DevOps mode.** Setup (run by Mira at kickoff): check `az` and the `azure-devops` extension (if missing, tell the human the install command and wait); the token comes from `AZURE_DEVOPS_EXT_PAT`, and if it is unset Mira tells the human how to set it and stops. "Never write the token to a file, a log, a comms entry, or a command line." Verify access by listing work item types and board columns with `az boards`. Detect **Story type** from the types (User Story = Agile, Product Backlog Item = Scrum, Issue = Basic) and have the human confirm it. Pam proposes the **Status mapping** from ready, building, testing, in optimization, accepted, done to the board columns, and the human approves it once. Record Mode, Organization URL, Project, Area path, Story type and Status mapping in the Tracker section.
  4. **What gets written.** One bullet per row of the spec's section 3 table, starting with the verbs the test checks: "Create a Feature…", "Create the story…", "Move the card…", "Add a comment…", "Create a Bug…". Create the Bug or task before telling Mira, so Mira routes by ID. The record in `.agents/` is linked from the comment.
  5. **Security bugs.** In a public repo or a shared ADO project, "ID and severity only" go in the tracker; Seth keeps details in the gitignored local file.
  6. **When a call fails.** "Stop and tell Mira." Record the failed action in your comms file. Never fall back to local files silently.

- [ ] **Step 4: Add the rule to the shared block**

Insert as a new rule 5 in "Working rules" and renumber the later rules (check that nothing else references rule numbers: `grep -rn "rule [0-9]" plugins/product-delivery-claude`). Text, at most 600 bytes: stories, bugs and their status live where the Tracker section of `.agents/README.md` says (no section means local files). Follow the `tracker` skill to read or write them. If a tracker call fails, stop and tell Mira. Never put a token in a file.

- [ ] **Step 5: Run to verify they pass**

Run: `node --test tests`
Expected: all pass, including the "shared block stays compact" test.

- [ ] **Step 6: Commit** (on branch `feat/tracker-and-feature-gate`, created from `main` with the spec and this plan committed first)

```bash
git add plugins/product-delivery-claude tests docs/superpowers
git commit -m "Add the tracker skill and its shared rule"
```

---

### Task 2: Kickoff offers the choice

**Files:**
- Modify: `plugins/product-delivery-claude/skills/kickoff/SKILL.md` (decision table Pam row; step 2 sequence; README template)
- Modify: `tests/product-delivery-claude.test.mjs` (append)

**Interfaces:**
- Consumes: the Tracker section fields from Task 1.

- [ ] **Step 1: Write the failing test**

```js
test('kickoff offers the tracker choice and the README template has a Tracker section', () => {
  const kickoff = readFileSync(path.join(root, 'skills/kickoff/SKILL.md'), 'utf8');
  assert.match(kickoff, /\| Pam \| .*where stories, bugs and docs live/);
  assert.match(kickoff, /Azure DevOps/);
  assert.match(kickoff, /\n## Tracker\nMode: local \| azure-devops/);
  assert.match(kickoff, /`tracker` skill/);
});
```

- [ ] **Step 2: Run it; expect FAIL**

Run: `node --test tests/product-delivery-claude.test.mjs`

- [ ] **Step 3: Edit kickoff**
  - In "Project decisions", Pam's cell becomes: how the brief interview happens; where stories, bugs and docs live (local `.agents/` files or Azure DevOps); the definition of done.
  - In section 3 "Set up the workspace", after creating the files: ask the human for the tracker choice. If ADO, ask for the organization URL and project, then run the `tracker` skill's Azure DevOps setup before step 1 of the sequence.
  - In the `.agents/README.md` template add, after "Project-specific rules": `## Tracker` with the lines `Mode: local | azure-devops`, `Organization URL:`, `Project:`, `Area path:`, `Story type:`, `Status mapping:`.
  - In the workspace map table, note that `plan.md` and `bugs.md` are pointers to the tracker in ADO mode (keep both paths in the table; a test requires them).

- [ ] **Step 4: Run all tests; expect PASS** (`node --test tests`)

- [ ] **Step 5: Commit**: `git commit -m "Offer the tracker choice at kickoff"`

---

### Task 3: Workflows read and write the tracker

**Files:**
- Modify: `plugins/product-delivery-claude/skills/{plan,bug,status,retro,incident,release}/SKILL.md`
- Modify: `plugins/product-delivery-claude/agents/{pam,terry,mira}.agent.md` (one line each)
- Modify: `tests/product-delivery-claude.test.mjs` (append)

- [ ] **Step 1: Write the failing test**

```js
test('workflows that touch stories or bugs defer to the tracker skill', () => {
  for (const skill of ['plan', 'bug', 'status', 'retro', 'incident', 'release', 'feature']) {
    const text = readFileSync(path.join(root, 'skills', skill, 'SKILL.md'), 'utf8');
    assert.match(text, /`tracker` skill/, `${skill} does not mention the tracker skill`);
  }
  for (const agent of ['pam', 'terry', 'mira']) {
    const text = readFileSync(path.join(root, 'agents', `${agent}.agent.md`), 'utf8');
    assert.match(text, /`tracker` skill/, `${agent} does not mention the tracker skill`);
  }
});
```

- [ ] **Step 2: Run it; expect FAIL** (`feature` is covered by Task 4, so this test stays red for it until then. Run it again after Task 4.)

- [ ] **Step 3: Edit each skill with one added sentence, in the step that names `plan.md` or `bugs.md`**
  - `plan` line 10 and step 5: the story is read from, and its "ready" move is written to, the tracker per the `tracker` skill.
  - `bug` step 2: Terry files the bug through the `tracker` skill (`.agents/bugs.md` in local mode).
  - `status`: read the board and open bugs from the tracker per the `tracker` skill.
  - `retro`, `incident` step 8, `release` step 1: follow-up stories and the release story list come from, and go to, the tracker per the `tracker` skill.
  - `pam`, `terry`, `mira` agent files: one sentence each in the section that names their file: in ADO mode their records live in the tracker; follow the `tracker` skill. After editing agents, run the sync script (Task 5) before committing, because the generated Copilot agents embed the shared block.

- [ ] **Step 4: Run all tests.** Expected: PASS except the `feature` assertion, which passes after Task 4.

- [ ] **Step 5: Commit**: `git commit -m "Point the story and bug workflows at the tracker"`

---

### Task 4: Feature branch, build ↔ test loop, and the optimization gate

**Files:**
- Modify: `plugins/product-delivery-claude/skills/feature/SKILL.md` (description, steps 2, 4, 7 to 14)
- Modify: `plugins/product-delivery-claude/agents/optimus.agent.md` (new "The feature gate" section; lane stays no-new-behavior)
- Modify: `plugins/product-delivery-claude/shared/product-delivery-reference.md` (rule 7 wording)
- Modify: `tests/product-delivery-claude.test.mjs` (append)

**Interfaces:**
- Consumes: the `tracker` skill (Task 1) for creating stories, bugs and moving cards.

- [ ] **Step 1: Write the failing tests**

```js
test('feature uses a feature branch, an explicit loop, and a once-per-feature optimization gate', () => {
  const text = readFileSync(path.join(root, 'skills/feature/SKILL.md'), 'utf8');
  for (const phrase of ['feature/<id>', 'story/<id>', 'Optimization gate', 'Optimus', 'combined diff', 'single pull request',
    'until every acceptance criterion passes', 'escalate to the human']) {
    assert.ok(text.includes(phrase), `feature is missing: ${phrase}`);
  }
  assert.ok(text.indexOf('Optimization gate') > text.indexOf('Accept'), 'the gate comes after acceptance');
  assert.ok(text.indexOf('Optimization gate') < text.indexOf('Finish'), 'the gate comes before the pull request');
});

test('Optimus describes the gate, and the shared PR rule waits for it', () => {
  const optimus = readFileSync(path.join(root, 'agents/optimus.agent.md'), 'utf8');
  assert.match(optimus, /feature gate/i);
  assert.match(optimus, /files? (a )?bugs?/i);
  assert.match(optimus, /doesn't fix|does not fix/i);
  const reference = readFileSync(path.join(root, 'shared/product-delivery-reference.md'), 'utf8');
  assert.match(reference, /optimization gate passes/);
  assert.ok(reference.length < 9000);
});
```

- [ ] **Step 2: Run them; expect FAIL**

- [ ] **Step 3: Edit `feature`**
  - Description: add that Optimus gates the finished feature.
  - Step 2: Pam creates the feature and its stories through the `tracker` skill.
  - Step 4: create `feature/<id>` from main; each story gets `story/<id>` from it; accepted stories merge into `feature/<id>`; every agent commits on the branch Mira names.
  - Steps 7 and 8 become one step "Build and test, in a loop": builders build; Terry (and Eric if user-facing, Dana for tracking events) test; each failure is filed as a bug through the `tracker` skill and routed by Mira to its owner; repeat until every acceptance criterion passes. After 3 failed rounds on one story, Mira must escalate to the human.
  - Keep security, code review, accessibility, verify, accept as per-story steps; renumber.
  - New step after the last story is accepted, titled **Optimization gate**: Optimus reviews the combined diff of `feature/<id>` against main for duplication, dead code, tangled logic and measured slow spots, to the targets in `.agents/optimization.md`, confirming behavior is unchanged and tests are green. Pass: Optimus comments on the feature and records the result in `.agents/optimization.md`. Fail: Optimus comments on the affected stories and files a bug for each problem through the `tracker` skill; they go back through the build and test loop and then the gate runs again; Optimus does not fix them. After 3 failed gate rounds, escalate to the human.
  - Finish: Tress writes docs and CHANGELOG; Mira pushes `feature/<id>` and opens a single pull request to main with Vera's records and the gate result linked; the human merges.
  - Add the sentence "see the `tracker` skill" wherever stories or bugs are written.

- [ ] **Step 4: Edit Optimus and the shared rule**
  - `optimus.agent.md`: add "The feature gate" under "You own": run when Mira asks, once per feature; review only; on a fail file bugs and comment, never fix; results go in `.agents/optimization.md`.
  - Shared rule 7: change "once Vera passes" to "once Vera passes and, for a feature, the optimization gate passes".

- [ ] **Step 5: Run all tests; expect PASS** (including Task 3's `feature` assertion and the size cap)

- [ ] **Step 6: Commit**: `git commit -m "Gate each feature with Optimus before the pull request"`

---

### Task 5: Regenerate the Copilot package, update docs, finish

**Files:**
- Modify (generated): `plugins/product-delivery-copilot/**`
- Modify: `plugins/product-delivery-claude/README.md`, `docs/product-delivery-questions.md`

- [ ] **Step 1: Regenerate**

Run: `node scripts/sync-product-delivery.mjs`
Expected: it lists the updated files, including `skills/tracker`; no error.

- [ ] **Step 2: Check the diff**

Run: `git status --short` and `git diff --stat`
Expected: changes only under `plugins/product-delivery-*`, `tests/`, `docs/`. On this machine `--check` may still fail for line endings; a clean second run of the sync that reports "Updated" for nothing is the pass condition.

- [ ] **Step 3: Update docs**
  - `plugins/product-delivery-claude/README.md`: add a short "Choosing a tracker" section (local or ADO, the PAT variable, the `az` extension) and a line about the feature gate.
  - `docs/product-delivery-questions.md`: mark P1 and P2 applied on 2026-12-21, with a pointer to the spec.

- [ ] **Step 4: Run the full suite**

Run: `node --test tests`
Expected: all pass, including the Copilot counterpart tests (a `tracker` skill exists in both packages).

- [ ] **Step 5: Commit, push, open the pull request for the human to merge**

```bash
git add -A plugins docs tests
git commit -m "Regenerate the Copilot package and document the tracker choice"
git push -u origin feat/tracker-and-feature-gate
gh pr create --fill
```
