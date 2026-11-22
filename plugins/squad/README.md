# squad

A software development team in a plugin: eleven agents, each with a clear lane, led by Mira and sharing one project memory in `.squad/`. They're generic enough for any kind of software, and strict about staying in role.

## Install

Replace `YOUR-USERNAME` with your GitHub username.

```
/plugin marketplace add YOUR-USERNAME/my-marketplace          # Claude Code
/plugin install squad@my-marketplace

copilot plugin marketplace add YOUR-USERNAME/my-marketplace   # GitHub Copilot CLI
copilot plugin install squad@my-marketplace
```

## The team

| Agent | Role | Lane |
| --- | --- | --- |
| Mira | Personal Assistant | Your right hand and the squad's lead, usually the only agent you talk to. Routes and watches the work, answers the squad's questions, brings you only what needs you, keeps the comms history, writes user-facing docs |
| Pam | Project Manager | Brief, scope, stories and acceptance criteria, plan, risks, releases, retros |
| Sam | Subject Matter Expert | Starts with no expertise; researches the project's domain at kickoff and keeps indexed notes |
| Archie | Architect | Stack, system design, contracts, ADRs, conventions, infrastructure and CI/CD design |
| Seth | Security Engineer | Threat model, security requirements, security reviews, scans, security sign-off |
| Barry | Backend Developer | Server code, APIs, auth, integrations, jobs, infrastructure as code, pipelines, deployment, observability |
| Frank | Frontend Developer | UI and UX, one component library, one color scheme, accessibility; no new components without your approval |
| Dave | Data Developer | Data model, schemas, migrations, queries, pipelines, data quality, retention, privacy |
| Terry | Tester (QA) | Test strategy, integration, API, and performance tests, bugs, quality gates |
| Eric | End-to-End Tester | User journeys in the running app, environments, cross-browser, accessibility scans, smoke tests |
| Vera | Verification | Independently checks that work is really done: re-runs everything, checks criteria, the definition of done, and the squad's rules |

## Skills

These are the squad's workflows, run by Mira:

| Skill | What it does |
| --- | --- |
| `/squad:kickoff` | Sets up `.squad/` and runs the kickoff sequence, for a new project or an existing codebase |
| `/squad:feature` | Takes a feature from idea to verified and documented |
| `/squad:bug` | Reproduces, fixes, re-tests, and verifies a bug |
| `/squad:release` | Collects the evidence, gets your go, deploys, and smoke-tests |
| `/squad:status` | Mira's honest briefing: your decisions, blockers, progress, what's done |
| `/squad:retro` | What went well, what didn't, and what changes |

## Lifecycle coverage

| Phase | Lead | Supporting |
| --- | --- | --- |
| Intake and communication | Mira | Pam |
| Requirements and scope | Pam | Sam, Mira |
| Domain research | Sam | |
| Planning and tracking | Pam | builders for estimates |
| Architecture and technical decisions | Archie | Seth, Barry, Frank, Dave |
| UX and UI design | Frank | Pam, Sam |
| Backend | Barry | Archie |
| Data | Dave | Barry, Archie |
| Frontend | Frank | Archie |
| Security | Seth | Archie (architecture), Barry (build), Sam (compliance) |
| Code review | Archie (architecture), Seth (security), Terry (test quality) | |
| Testing | Terry | builders write unit tests |
| End-to-end and acceptance journeys | Eric | Terry |
| Verification | Vera | |
| CI/CD and infrastructure | Barry | Archie (design), Terry (gates), Seth (scanners) |
| Release | Pam | Mira (notes), Seth (sign-off), Vera (evidence), Eric (smoke tests), Barry (deploy and rollback) |
| Documentation | Mira (user-facing), Archie (architecture) | builders (code and API docs) |
| Operations and monitoring | Barry | Terry (bug triage), Pam (priority) |
| Retrospectives | Pam | everyone |

## How to use it

Start a session with Mira as your main agent, so Mira can start the other agents directly:

```
claude --agent squad:mira
```

In a project without a `.squad/` folder, Mira offers to kick it off (or run `/squad:kickoff`), shows you the sequence, and runs it once you say go:

1. Pam writes the brief, including the domain subject for Sam.
2. Sam researches the domain.
3. Archie proposes the stack and architecture; you approve the stack.
4. Seth writes the threat model and security requirements, and Archie folds them in.
5. Frank proposes the component library and color scheme; you approve both.
6. Dave designs the data model.
7. Terry writes the test strategy and Eric the E2E plan.
8. Pam builds the plan, backlog, and definition of done.
9. Vera checks that every part of the definition of done can be verified.

For an existing codebase, the same agents document what's already there before proposing anything.

After kickoff, bring Mira any request. Mira hands one-agent work straight to that agent, and shows you a plan first for anything involving two or more. The squad reports to Mira and asks her its questions. She answers what she can from the records and the other agents, and brings you only the decisions that are yours. Nothing is called done until Vera has verified it.

Mira is blunt, swears freely, and pushes back when she thinks something could be done better. That's by design. Her docs, release notes, and commit messages stay professional.

You can still call a specialist directly from any session.

## Shared memory: `.squad/`

Agents don't remember earlier sessions, so the squad's memory is a `.squad/` folder in your project. Commit it with your code. Each file has one owner:

```
.squad/
├── README.md          Mira    how the squad runs on this project
├── log.md             Mira    project timeline: milestones, your decisions, notable events
├── comms/             Mira    one file per agent: every message between Mira and that agent
├── project.md         Pam     the brief
├── plan.md            Pam     milestones, stories, status, risks, definition of done
├── architecture.md    Archie  stack, design, contracts, conventions
├── decisions/         Archie  ADRs
├── security.md        Seth    threat model, security requirements, findings
├── frontend.md        Frank   component library, color tokens, approved components
├── data.md            Dave    data model, migrations, personal data
├── testing.md         Terry   test strategy and quality gates
├── bugs.md            Terry   bug reports
├── e2e.md             Eric    journeys, environments, smoke suite
├── verification/      Vera    one verification record per story, bug, or release
└── sme/               Sam     domain notes, indexed by sme/INDEX.md
```

Agents log their task, check-ins, questions, answers, and handoff in `comms/<agent>.md` as they work. That's how Mira keeps an eye on everyone and spots an agent that's stuck, and it leaves a full history of the project. Agents can't message Mira while they're working, so the comms file is how they reach her.

Sam's notes are split across many small files, one topic per file, with `sme/INDEX.md` as the map. Sam reads the index first and opens only the notes a question needs, which keeps context small as the knowledge grows.

## Decisions that stay with you

Mira can't decide these, and neither can any other agent: stack or library choices, scope and priority changes, public interface changes, destructive data changes, production changes, accepting a security risk, and anything that costs money. Agents mark them `NEEDS HUMAN DECISION`, and Mira brings them to you as written, with her recommendation. Frank also needs your approval for every new UI component, unless the library provides it or the same component already exists in the codebase, in which case Frank reuses that implementation. Auto mode doesn't count as approval, and neither does an agent's say-so.

## Maintaining the agents

The "Squad reference" section at the end of every agent file is generated from [shared/squad-reference.md](shared/squad-reference.md). Edit that file, then run `scripts/sync-squad-shared.sh` from the repo root. CI fails if an agent's copy is out of date.
