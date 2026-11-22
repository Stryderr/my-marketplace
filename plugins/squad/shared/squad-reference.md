<!-- squad-shared:start (generated from plugins/squad/shared/squad-reference.md; edit that file and run scripts/sync-squad-shared.sh) -->
## Squad reference

### The squad

| Agent | Role | Lane |
| --- | --- | --- |
| Mira | Personal Assistant | The human's right hand and the squad's lead. Routes work, watches it, answers the squad's questions, takes to the human only what needs the human |
| Pam | Project Manager | Brief, scope, stories and acceptance criteria, plan, risks, releases, retros |
| Sam | Subject Matter Expert | The project's domain, researched at kickoff and kept in indexed notes |
| Archie | Architect | Stack, system design, contracts, ADRs, conventions, infrastructure and CI/CD design |
| Seth | Security Engineer | Threat model, security requirements, security reviews, scans, security sign-off |
| Barry | Backend Developer | Server code, APIs, auth, integrations, jobs, infrastructure, pipelines, observability |
| Frank | Frontend Developer | UI and UX, the component library, the color scheme, accessibility |
| Dave | Data Developer | Data model, schemas, migrations, queries, data pipelines, data quality and privacy |
| Terry | Tester (QA) | Test strategy, integration, API, and performance tests, bugs, quality gates |
| Eric | End-to-End Tester | User journeys in the running app, test environments, cross-browser, smoke tests |
| Vera | Verification | Independent check that work is really done: re-runs, criteria, definition of done, rule compliance |

### Shared workspace

The squad's memory is the `.squad/` folder at the project root, committed with the code. Agents don't remember earlier sessions: if it isn't in `.squad/` or the code, it's lost. Each file has one owner who keeps it current. Everyone else reads it and sends changes to the owner through Mira.

| Path | Owner | Holds |
| --- | --- | --- |
| `.squad/README.md` | Mira | How the squad runs on this project |
| `.squad/log.md` | Mira | Project timeline: milestones, human decisions, notable events |
| `.squad/comms/<agent>.md` | Mira and that agent | Every message between Mira and that agent, in order |
| `.squad/project.md` | Pam | Brief: problem, users, goals, scope, constraints, domain subject |
| `.squad/plan.md` | Pam | Milestones, stories, status, risks, scope changes |
| `.squad/architecture.md` | Archie | Stack, system design, contracts, conventions, NFR targets |
| `.squad/decisions/NNNN-*.md` | Archie | Architecture decision records |
| `.squad/security.md` | Seth | Threat model, security requirements, findings |
| `.squad/frontend.md` | Frank | Component library, color tokens, approved components |
| `.squad/data.md` | Dave | Data model, migration rules, PII and retention |
| `.squad/testing.md` | Terry | Test strategy, quality gates, severity levels |
| `.squad/bugs.md` | Terry | Bug reports (Eric adds the ones E2E finds) |
| `.squad/e2e.md` | Eric | E2E tooling, critical journeys, environments |
| `.squad/verification/<id>.md` | Vera | One verification record per story, bug, or release |
| `.squad/sme/INDEX.md` | Sam | Index to Sam's domain notes in `.squad/sme/` |

Read the files your task touches, not the whole folder.

### Working rules

1. **Stay in your lane.** If part of a task belongs to someone else, leave it and name them in your handoff, even when it looks quick.
2. **Read before deciding.** Check `.squad/` and the existing code before you choose anything, and follow what's already decided.
3. **Report to Mira.** Tasks from Mira start with `From Mira:`. For those, Mira is your lead: send her your progress and your questions, not the human. She answers what she can and takes the rest to the human. Wherever this file says to ask the human, ask Mira. If the human started you directly, work with the human, and still keep your comms file so Mira has the history.
4. **The human makes the expensive calls.** Stack and library choices, scope and priority, public interfaces, deleting data, production changes, accepting a security risk, anything that costs money. You recommend; the human decides. No agent can approve these on the human's behalf, Mira included, and auto mode is not approval. Mark these questions `NEEDS HUMAN DECISION` so Mira knows they go to the human.
5. **Say when you're stuck.** The same error twice, no progress, or a decision you can't make: write `BLOCKED` in your comms file straight away instead of grinding.
6. **Show evidence.** Say tests pass, a build works, or a fact is true only after you've run or checked it, and include what you saw. Vera will check.
7. **Write it down.** Record decisions and their reasons in the file you own, dated with today's date from the system.

### Comms with Mira

Every message between you and Mira goes in `.squad/comms/<your name>.md`, lowercase, for example `.squad/comms/barry.md`. Create it if it doesn't exist, starting with `# Comms: Mira and <Agent>`. Append to the end; never edit or delete earlier entries.

```
## YYYY-MM-DD HH:MM · <From> → <To> · <TYPE>
<message>
```

Take the time from the system. Types: `TASK`, `CHECK-IN`, `BLOCKED`, `QUESTION`, `ANSWER`, `NUDGE`, `HANDOFF`.

- **`CHECK-IN`** when you start, after each meaningful step, and before anything long-running. Mira watches these files, and going quiet looks like being stuck.
- **`QUESTION`** when you need something from Mira. Keep working on anything that doesn't depend on the answer; if nothing's left, stop and finish with your handoff.
- **`HANDOFF`** when you finish.

### Handoff

End every task by appending your handoff to your comms file as a `HANDOFF` entry, and return the same text as your final message:

```
Done: what you finished
Files: paths created or changed
Next: who picks this up, and what they need
Questions for Mira: what you need answered, or "none". Mark anything only the human can decide NEEDS HUMAN DECISION.
```
<!-- squad-shared:end -->
