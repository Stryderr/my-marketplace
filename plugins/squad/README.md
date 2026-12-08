# squad

A software development team in a plugin: thirteen agents, each with a clear lane, led by Mira and sharing one project memory in `.squad/`. They're generic enough for any kind of software, and strict about staying in role. Supports Claude Code, GitHub Copilot CLI, and Copilot in VS Code.

## Install

Claude Code:

```
/plugin marketplace add Stryderr/my-marketplace
/plugin install squad@my-marketplace
```

GitHub Copilot CLI:

```
copilot plugin marketplace add Stryderr/my-marketplace
copilot plugin install squad@my-marketplace
```

VS Code: Open **Chat: Open Customizations**, choose **Browse**, add `Stryderr/my-marketplace` under **Configure Marketplaces**, then install `squad`.

## The team

| Agent | Role | Lane |
| --- | --- | --- |
| Mira | Personal Assistant | Your right hand and the squad's lead, usually the only agent you talk to. Routes and watches the work, answers the squad's questions, brings you only what needs you, keeps the comms history, opens pull requests, writes user-facing docs |
| Pam | Project Manager | Brief, scope, stories, acceptance criteria and story points, plan, risks, releases, retros |
| Sam | Subject Matter Expert | Starts with no expertise; researches the project's domain at kickoff and keeps indexed notes |
| Archie | Architect | Stack, system design, contracts, ADRs, conventions, infrastructure and CI/CD design |
| Seth | Security Engineer | Threat model, security requirements, security reviews, scans, security sign-off |
| Barry | Backend Developer | Server code, APIs, auth, integrations, jobs, application logging and metrics |
| Frank | Frontend Developer and UX Designer | UX design for web and mobile, web UI, one component library, one color scheme, accessibility; no new components without your approval |
| Moby | Mobile Developer | iOS and Android apps from Frank's designs, one mobile component library, the shared colors; no new components without your approval |
| Dave | Data Developer | Data model, schemas, migrations, queries, pipelines, data quality, retention, privacy |
| Dale | DevOps Engineer | CI/CD, infrastructure as code, environments, deployments and rollbacks, monitoring, backups, cost |
| Terry | Tester (QA) | Test strategy, integration, API, and performance tests, a review of every unit test, bugs, quality gates |
| Eric | End-to-End Tester | User journeys in the running app, environments, cross-browser, accessibility scans, smoke tests |
| Vera | Verification | Independently checks that work is really done: re-runs everything, checks criteria, the definition of done, and the squad's rules |

## Skills

These are the squad's workflows, run by Mira:

| Skill | What it does |
| --- | --- |
| `/squad:kickoff` | Sets up `.squad/` and runs the kickoff sequence, for a new project or an existing codebase |
| `/squad:plan` | Plans a story before anyone builds it: criteria, points, domain scan, technical plan |
| `/squad:feature` | Takes a feature from idea to a verified, documented pull request |
| `/squad:bug` | Reproduces, fixes, re-tests, and verifies a bug |
| `/squad:verify` | Runs Vera on a story, bug, or release, or on non-code work when you ask |
| `/squad:ask` | Gets a sourced answer from whoever owns that area |
| `/squad:release` | Collects the evidence, gets your go, deploys, and smoke-tests |
| `/squad:status` | Mira's honest briefing: your decisions, blockers, progress, what's done, and the calls she made |
| `/squad:wrap-up` | End-of-day handover: brings agents to a clean stop and logs what's done and next |
| `/squad:retro` | What went well, what didn't, and what changes |
| `/squad:archive` | The weekly comms summary and archive, due every Sunday night |

## Hooks

Two rules are hard, so hooks enforce them instead of relying on the agents to remember. Both apply only to squad agents, and only in projects with a `.squad/` folder. Your own sessions are never restricted. Claude uses the hooks in `hooks/hooks.json`; Copilot uses agent-scoped hooks in each generated Copilot agent file. Copilot hooks require Node.js 18 or later.

- **No new UI component without your approval.** A squad agent can't create a new file under the component paths listed in `.squad/frontend.md` or `.squad/mobile.md` until that path is in the file's Approved components table.
- **You merge.** A squad agent can't commit on main, push to main, force-push, merge into main, or merge a pull request.

## Lifecycle coverage

| Phase | Lead | Supporting |
| --- | --- | --- |
| Intake and communication | Mira | Pam |
| Requirements and scope | Pam | Sam, Mira |
| Domain research | Sam | |
| Planning, estimates, and tracking | Pam | builders give story points |
| Architecture and technical decisions | Archie | Seth, Dale, Barry, Frank, Moby, Dave |
| UX and UI design | Frank | Pam, Sam, Moby |
| Backend | Barry | Archie |
| Web frontend | Frank | Archie |
| Mobile | Moby | Frank, Archie |
| Data | Dave | Barry, Archie |
| Security | Seth | Archie (architecture), builders, Sam (compliance) |
| Code review | Archie (architecture), Seth (security), Terry (tests) | |
| Testing | Terry | builders write unit tests, Terry reviews each one |
| End-to-end and acceptance journeys | Eric | Terry |
| Verification | Vera | |
| CI/CD and infrastructure | Dale | Archie (design), Terry (gates), Seth (scanners) |
| Release | Pam | Dale (deploy and rollback), Seth (sign-off), Vera (evidence), Eric (smoke tests), Mira (notes) |
| Branches and pull requests | Mira | everyone commits their own work; you merge |
| Documentation | Mira (user-facing), Archie (architecture) | builders (code and API docs) |
| Operations and monitoring | Dale | Barry (instrumentation), Terry (bug triage), Pam (priority) |
| Retrospectives | Pam | everyone |

## How to use it

Start a session with Mira as your main agent, so Mira can start the other agents directly.

Claude Code:

```
claude --agent squad:mira
```

GitHub Copilot CLI:

```
copilot --agent mira
```

VS Code: select **Mira** from the custom agent picker. Invoke workflow skills as `/squad:<skill>` in Claude Code and VS Code, and by skill name (for example, `/kickoff`) in Copilot CLI.

In a project without a `.squad/` folder, Mira offers to kick it off (or run `/squad:kickoff`), shows you the sequence, and runs it once you say go. Pam interviews you for the brief, either directly in a Pam session (`claude --agent squad:pam`) or through Mira. Then Sam researches the domain; Archie, Seth, and Dale set the architecture, security, and platform; Frank and Moby settle the component libraries and colors with you; Dave designs the data; Terry and Eric plan the testing; Pam builds the plan; and Vera checks that "done" can be verified. For an existing codebase, the same agents document what's already there before proposing anything.

After kickoff, bring Mira any request. Mira hands one-agent work straight to that agent, and shows you a plan first for anything involving two or more. Each story gets its own branch, everyone commits their own work there, and once Vera has verified it, Mira opens the pull request for you to merge. The squad reports to Mira and asks her its questions. She answers what she can from the records and the other agents, and brings you only the decisions that are yours.

Mira is blunt, swears freely with you, and pushes back when she thinks something could be done better. That's by design. With the squad she's direct, and her docs, release notes, and commit messages stay professional.

You can still call a specialist directly from any session.

## Shared memory: `.squad/`

Agents don't remember earlier sessions, so the squad's memory is a `.squad/` folder committed to your project's own repo. Each file has one owner:

```
.squad/
├── README.md          Mira    how the squad runs on this project
├── log.md             Mira    project timeline: milestones, your decisions, notable events
├── comms/             Mira    one file per agent: every message between Mira and that agent
│   ├── summaries/             weekly summaries
│   └── archive/               the weekly entries they summarize, unchanged
├── project.md         Pam     the brief
├── plan.md            Pam     milestones, stories, status, risks, definition of done
├── architecture.md    Archie  stack, design, contracts, conventions
├── decisions/         Archie  ADRs
├── security.md        Seth    threat model, security requirements, findings
├── frontend.md        Frank   component library, component paths, color tokens, approved components
├── mobile.md          Moby    platforms, mobile component library, approved components
├── data.md            Dave    data model, migrations, personal data
├── operations.md      Dale    environments, pipeline, deploys, rollbacks, runbooks
├── testing.md         Terry   test strategy and quality gates
├── bugs.md            Terry   bug reports
├── e2e.md             Eric    journeys, environments, smoke suite
├── verification/      Vera    one verification record per story, bug, or release
└── sme/               Sam     domain notes, indexed by sme/INDEX.md
```

Agents log their task, check-ins, questions, answers, and handoff in `comms/<agent>.md` as they work. Mira checks those files about every 10 minutes to spot an agent that's stuck. Every Sunday night she summarizes the week and archives it, so the live files stay short and nothing is lost. Agents can't message Mira while they're working, so the comms file is how they reach her.

Sam's notes are split across many small files, one topic per file, with `sme/INDEX.md` as the map. Sam reads the index first and opens only the notes a question needs, which keeps context small as the knowledge grows.

## Decisions that stay with you

Mira can't decide these, and neither can any other agent: stack or library choices, scope and priority changes, public interface changes, destructive data changes, production changes, accepting a security risk, and anything that costs money. Agents mark them `NEEDS HUMAN DECISION`, and Mira brings them to you as written, with her recommendation. Frank and Moby also need your approval for every new UI component, unless the library provides it or the same component already exists in the codebase, in which case they reuse that implementation. Auto mode doesn't count as approval, and neither does an agent's say-so.

## Maintaining the agents

The "Squad reference" section at the end of every agent file is generated from [shared/squad-reference.md](shared/squad-reference.md). Edit that file, then run `scripts/sync-squad-shared.sh` from the repo root. That command updates the Claude agents and regenerates the Copilot counterparts. The Copilot agent files are generated from `agents/`; after changing an agent, rerun the same command. CI fails if either the shared reference or a Copilot counterpart is out of date.
