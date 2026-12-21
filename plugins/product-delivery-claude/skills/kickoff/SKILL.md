---
name: kickoff
description: Start the team on a project. Sets up the .agents/ workspace and runs the kickoff sequence, for a brand-new project or for an existing codebase the team is joining. Use when the human asks to kick off, start, set up, or onboard the team, or when .agents/project.md doesn't exist yet.
---

# Kickoff

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

## 1. Check where things stand

- **`.agents/project.md` exists**: kickoff already happened. Say so, summarize what's there, and ask which steps to redo. Never overwrite an owner's file without the human's OK.
- **Legacy `.squad/` exists and `.agents/` does not**: run `git mv .squad .agents` before continuing.
- **Both legacy `.squad/` and `.agents/` exist**: preserve `.agents/skills/`; move legacy Product Delivery files and directories only when their destination does not exist. If any destination conflicts, stop and ask the human how to reconcile it. Never overwrite either copy.
- **No Product Delivery workspace, and little or no code**: a **new project**.
- **No Product Delivery workspace, but an existing codebase**: an **existing project**. The team documents what's there before proposing changes to it.

## 2. Show the plan

Show the human the sequence for this mode as one routing plan, and wait for their OK. The OK covers the sequence; each step's human decisions still go to the human.

Ask how they want Pam's interview for the brief: directly with Pam, in a session they start with `claude --agent product-delivery-claude:pam` or `copilot --agent pam` (or by selecting Pam in VS Code), or through you, with you passing Pam's questions on word for word. Either way, Pam logs every question and answer in her comms file.

## 3. Set up the workspace

Create a `Product Delivery/kickoff` branch. Create `.agents/README.md` and `.agents/log.md` from the templates below, and an empty `.agents/comms/`. Leave `.agents/skills/` untouched. Owners create their own files during their steps.

Then ask the human where stories, bugs and docs will live: local `.agents/` files (the default) or Azure DevOps. For Azure DevOps, ask for the organization URL and the project, then run the Azure DevOps setup in the `tracker` skill before step 1 of the sequence. Record the answer in the Tracker section of `.agents/README.md`.

## 4. Run the sequence

| # | Agent | New project | Existing project |
| --- | --- | --- | --- |
| 1 | Pia | Opportunity brief: the problem, the users, and the outcomes with how they are measured | Document what the product is for today, who uses it, and the outcomes it should drive |
| 2 | Pam | Brief, from the human's answers | Brief, including what the product does today and what's changing |
| 3 | Sam | Research the domain | Research the domain |
| 4 | Bea | Turn the brief into the first requirements register and process map | Record what the product does today as requirements and a process map |
| 5 | Enzo | Set principles and technology standards with the human, if there is a wider portfolio of systems to align with; otherwise log "not applicable" | Record the standards the product already follows, and where it deviates from them |
| 6 | Archie | Propose stack, architecture, and contract and diagram formats; the human approves the stack and formats Also write `.agents/standards.md`: the project's lint, format, naming, and commit conventions, as additions to the `standards` skill. | Document the current stack and architecture, write ADRs for decisions already baked in, list tech debt Also write `.agents/standards.md` from the conventions the code already follows. |
| 7 | Seth | Baseline standard (the human decides), threat model, and security requirements for the design | Threat model of what exists, plus a first scan of dependencies, secrets, and code |
| 8 | Cora | Which regulations apply (the human confirms), the first controls map and data inventory with Dave, and the license policy | Which regulations apply today, an inventory of the data held and licenses used, and the gaps |
| 9 | Archie | Fold Seth's requirements into the design | Fold Seth's requirements into the architecture and tech debt list |
| 10 | Devon | Environments, pipeline, and deploy plan, to Archie's design, plus the observability level, proposed with Barry for the human to decide | Document the current environments, pipeline, and deploy process |
| 11 | Sasha | SLOs, alerting policy, incident process, and first runbooks, working with Devon's monitoring; the human approves the SLOs | SLOs for what runs today, an inventory of alerts and runbooks, and the gaps |
| 12 | Frank, if there's a UI | UX direction; propose the component library, component paths, color scheme (light and dark), and accessibility target; the human approves the library, colors, and target | Record the library, paths, and colors in use. If there's more than one library, or raw colors everywhere, the human picks the one to standardize on, and how old code moves over: as stories touch it, in a cleanup milestone, or not at all |
| 13 | Moby, if there's a mobile app | Propose the mobile component library and component paths, using Frank's colors; the human approves the library | Record the mobile library and paths in use |
| 14 | Ally, if there's a UI | Accessibility review plan to the target, and a design review of Frank's flows | A baseline audit of the existing UI against the target |
| 15 | Dave, if data is stored | Design the data model | Document the current schema and migration setup |
| 16 | Terry and Eric, in parallel | Test strategy; E2E plan | The same, starting from the existing tests, with a baseline of what passes today |
| 17 | Dana | Metric definitions and the first tracking plan, from Pia's outcomes; the human approves what is tracked | Inventory what is tracked today, and resolve conflicting metric definitions |
| 18 | Tress | Docs plan: where docs live, the style, and a README skeleton | Inventory the existing docs and mark the stale ones |
| 19 | Sue | Support channels, triage rules, and the known-issues list; the human approves the response targets | Import known issues from existing tickets, and set triage rules |
| 20 | Optimus, existing project only | Not applicable until there is code | Baseline performance, and list duplication, dead code, and hot spots as the first refactor backlog |
| 21 | Rex | First risk register, from the brief, the design, and the threat model | Risk register for what exists: fragile areas, debt, and unknowns |
| 22 | Rhea | Versioning scheme, release cadence, and change windows; the human decides | Document how releases go today, then propose the scheme and cadence |
| 23 | Pam | Milestones, backlog with story points from the builders, definition of done | The same |
| 24 | Vera | Check that every definition-of-done item can be verified | The same |

After each step, read the handoff, answer what you can, take `NEEDS HUMAN DECISION` items to the human, and log it. Skip steps that don't apply and log why under "Not applicable" in `.agents/README.md`.

## Project decisions

Each agent brings its project decisions to its kickoff step, with options and a recommendation. The human decides, the owner records the answer in their file, and from then on the team adapts to it.

| Agent | Brings to kickoff |
| --- | --- |
| Pam | How the brief interview happens; where stories, bugs and docs live (local `.agents/` files or Azure DevOps); the definition of done |
| Pia | How outcomes are measured, and how the roadmap order is decided |
| Bea | Who the stakeholders are, and whose requirements win when they conflict |
| Sam | The domain subject and its scope |
| Enzo | The principles and technology standards, and whether there is a wider portfolio to align with |
| Archie | Stack, architecture, contract and diagram formats, and the project standards in `.agents/standards.md` |
| Seth | The baseline security standard |
| Devon | Environments, cloud provider and infrastructure tooling, and the observability level, with Barry |
| Frank | Component library and paths, color scheme (light and dark), accessibility target, whether typography and spacing are locked as tokens, styling approach, and for existing code, how old UI moves to the standard |
| Moby | Platforms and versions, framework, mobile component library |
| Dave | The database, with Archie; retention; migration tooling |
| Terry | Coverage target, tests before or alongside the build, performance testing scope |
| Eric | E2E tooling for each platform, browser and device matrix, visual regression, the production smoke suite |
| Rex | How much risk review: every story, only risky ones, or releases only |
| Cora | Which regulations apply, and the license policy |
| Sasha | The SLOs and error budgets, and who is on call |
| Ally | Which assistive technologies and platforms to test |
| Dana | The metric definitions, and what may be tracked |
| Sue | Support channels and response targets |
| Rhea | The versioning scheme, release cadence, and freeze rules |
| Tress | Where docs live, whether there is a docs site, and the style |
| Optimus | Performance targets worth baselining, and how refactors are scheduled: with stories, in a cleanup milestone, or not at all |
| Vera | Whether every definition-of-done item can actually be verified |

## 5. Wrap up

Tell the human what was decided, what's still open, and what the first milestone is. Add a "Kickoff complete" entry to `.agents/log.md`, push the `Product Delivery/kickoff` branch, and open a pull request for the human to merge.

## Templates

`.agents/README.md`:

```
# Product Delivery: <project name>
Kicked off: YYYY-MM-DD    Mode: new | existing
Start a Claude Code session with `claude --agent product-delivery-claude:mira`, a Copilot CLI session with `copilot --agent mira`, or select Mira in the VS Code custom agent picker.

## Project-specific rules
Anything the human wants done differently from the agents' defaults.

## Tracker
Mode: local | azure-devops
Organization URL:
Project:
Area path:
Story type:
Status mapping:

## Not applicable
Kickoff steps or roles that don't apply to this project, and why.

## Workspace map
What each file in `.agents/` holds, and who owns it.

| Path | Owner | Holds |
| --- | --- | --- |
| `.agents/README.md` | Mira | How the team runs on this project, and this map |
| `.agents/log.md` | Mira | Project timeline: milestones, human decisions, notable events |
| `.agents/comms/<agent>.md` | Mira and that agent | Every message between Mira and that agent, in order |
| `.agents/comms/summaries/`, `archive/` | Mira | Weekly summaries, and the archived entries they cover |
| `.agents/product.md` | Pia | Vision, users, outcomes and metrics, roadmap, research log, opportunity briefs |
| `.agents/project.md` | Pam | Brief: problem, users, goals, scope, constraints, domain subject |
| `.agents/plan.md` | Pam | Milestones, stories, status, risks, scope changes (in Azure DevOps mode, a pointer to the tracker) |
| `.agents/specs/<id>.md` | Pam | One spec per feature that needs one |
| `.agents/requirements.md` | Bea | Requirements register, process maps, open questions, traceability |
| `.agents/sme/INDEX.md` | Sam | Index to the domain notes in `.agents/sme/` |
| `.agents/architecture.md` | Archie | Stack, system design, contracts, conventions, NFR targets |
| `.agents/decisions/NNNN-*.md` | Archie | Architecture decision records |
| `.agents/standards.md` | Archie | Project additions to the `standards` skill |
| `.agents/enterprise.md` | Enzo | Principles, technology standards, reuse, approved deviations |
| `.agents/security.md` | Seth | Threat model, security requirements, findings |
| `.agents/risks.md` | Rex | Risk register: ratings, mitigations, owners, status |
| `.agents/compliance.md` | Cora | Applicable regulations, controls, data and license inventories, evidence, gaps |
| `.agents/frontend.md` | Frank | Component library and paths, color tokens, approved components |
| `.agents/mobile.md` | Moby | Platforms, mobile component library and paths, approved components |
| `.agents/accessibility.md` | Ally | Target, audit method, findings and status |
| `.agents/data.md` | Dave | Data model, migration rules, PII and retention |
| `.agents/operations.md` | Devon | Environments, pipeline, deploy and rollback, monitoring |
| `.agents/reliability.md` | Sasha | SLOs, alerting policy, runbooks, capacity, incident index |
| `.agents/incidents/<id>.md` | Sasha | One record per incident, with the postmortem |
| `.agents/releases.md` | Rhea | Versioning, cadence, freeze rules, release history |
| `.agents/testing.md` | Terry | Test strategy, quality gates, severity levels |
| `.agents/bugs.md` | Terry | Bug reports (Eric adds the ones E2E finds); in Azure DevOps mode, a pointer to the tracker |
| `.agents/e2e.md` | Eric | E2E tooling, critical journeys, environments |
| `.agents/verification/<id>.md` | Vera | One verification record per story, bug, or release |
| `.agents/optimization.md` | Optimus | Performance baselines, refactor backlog, results log |
| `.agents/docs.md` | Tress | Doc inventory, style, known stale docs |
| `.agents/analytics.md` | Dana | Metric definitions, tracking plan, dashboards, experiments |
| `.agents/support.md` | Sue | Channels, triage rules, known issues, answer library, feedback |
```

`.agents/log.md`:

```
# Product Delivery log: <project name>
Append only, newest at the bottom. Full conversations are in comms/.
```
