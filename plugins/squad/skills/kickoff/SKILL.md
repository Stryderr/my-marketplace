---
name: kickoff
description: Start the squad on a project. Sets up the .squad/ workspace and runs the kickoff sequence, for a brand-new project or for an existing codebase the squad is joining. Use when the human asks to kick off, start, set up, or onboard the squad, or when .squad/project.md doesn't exist yet.
---

# Kickoff

This workflow is Mira's. If this session isn't running as Mira (`claude --agent squad:mira`), tell the human it's designed for a Mira session and ask whether to go ahead anyway.

## 1. Check where things stand

- **`.squad/project.md` exists**: kickoff already happened. Say so, summarize what's there, and ask which steps to redo. Never overwrite an owner's file without the human's OK.
- **No `.squad/`, and little or no code**: a **new project**.
- **No `.squad/`, but an existing codebase**: an **existing project**. The squad documents what's there before proposing changes to it.

## 2. Show the plan

Show the human the sequence for this mode as one routing plan, and wait for their OK. The OK covers the sequence; each step's human decisions still go to the human.

## 3. Set up the workspace

Create `.squad/README.md` and `.squad/log.md` from the templates below, and an empty `.squad/comms/`. Owners create their own files during their steps.

## 4. Run the sequence

| # | Agent | New project | Existing project |
| --- | --- | --- | --- |
| 1 | Pam | Brief, from the human's answers | Brief, including what the product does today and what's changing |
| 2 | Sam | Research the domain | Research the domain |
| 3 | Archie | Propose stack and architecture; the human approves the stack | Document the current stack and architecture, write ADRs for decisions already baked in, list tech debt |
| 4 | Seth | Threat model and security requirements for the design | Threat model of what exists, plus a first scan of dependencies, secrets, and code |
| 5 | Archie | Fold Seth's requirements into the design | Fold Seth's requirements into the architecture and tech debt list |
| 6 | Frank, if there's a UI | Propose the component library and color scheme; the human approves both | Record the library and colors in use. If there's more than one library, or raw colors everywhere, the human picks the one to standardize on |
| 7 | Dave, if data is stored | Design the data model | Document the current schema and migration setup |
| 8 | Terry and Eric, in parallel | Test strategy; E2E plan | The same, starting from the existing tests, with a baseline of what passes today |
| 9 | Pam | Milestones, backlog, definition of done | The same |
| 10 | Vera | Check that every definition-of-done item can be verified | The same |

After each step, read the handoff, answer what you can, take `NEEDS HUMAN DECISION` items to the human, and log it. Skip steps that don't apply and log why under "Not applicable" in `.squad/README.md`.

## 5. Wrap up

Tell the human what was decided, what's still open, and what the first milestone is. Add a "Kickoff complete" entry to `.squad/log.md`.

## Templates

`.squad/README.md`:

```
# Squad: <project name>
Kicked off: YYYY-MM-DD    Mode: new | existing
Start sessions with `claude --agent squad:mira`.

## Project-specific rules
Anything the human wants done differently from the agents' defaults.

## Not applicable
Kickoff steps or roles that don't apply to this project, and why.
```

`.squad/log.md`:

```
# Squad log: <project name>
Append only, newest at the bottom. Full conversations are in comms/.
```
