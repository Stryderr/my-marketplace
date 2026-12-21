---
name: plan
description: Plan a story before anyone builds it. Pam firms up the acceptance criteria and story points, Sam scans it for domain issues (in depth if it involves domain rules), Archie writes the technical plan, and Frank, Seth, Dave, or Devon weigh in where needed, until the story is ready. Use when the human asks to plan a story or feature, and before any story goes to a builder.
---

# Plan a story

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Every story is planned before any builder gets it. The input is a story ID from the tracker (`.agents/plan.md` in local mode; follow the `tracker` skill), or a description, in which case Pam writes the story first.

## Who weighs in

| If the story | Bring in |
| --- | --- |
| (always) | Pam, Sam (a quick domain scan), Archie (the technical plan) |
| involves domain rules, terms, or regulations | Sam, in depth |
| has UI or a user-facing flow | Frank, for UX, and Ally, for an accessibility review of the design |
| collects, stores, shares, or exposes personal or regulated data | Cora, for a compliance review |
| has a user-facing outcome that should be measured | Dana, to add the events to the tracking plan |
| touches auth, permissions, personal data, input handling, integrations, secrets, dependencies, or infrastructure | Seth, for security requirements |
| changes stored data | Dave |
| changes infrastructure, environments, or the pipeline | Devon |
| is risky, hard to undo, or touches production data | Rex, for a risk review |
| (when `.agents/enterprise.md` exists) | Enzo, to check the technical plan against the guardrails |

Show the human the routing plan and wait for their OK, as for any work involving two or more agents.

## Steps

1. **Pam**: make the acceptance criteria testable, with unhappy paths covered, and get story points from the builders who'll do the work. Split anything above 8.
2. **Sam**: a quick domain scan, or a deep check if the story involves domain rules.
3. **Archie**: write the technical plan into the story: the approach, the components and files affected, contract changes, the existing code it reuses, and the risks.
4. **Frank, Seth, Dave, Devon, Rex, Cora, Ally, Dana**: add their part to the plan, only where the table says they're needed.
5. **Ready**: once all of that is in, Pam marks the story ready, and moves it to the "ready" column when the tracker is Azure DevOps (see the `tracker` skill).
6. **Report**: tell the human the plan in a few lines, with the points, the risks, and anything that needs their decision.

Planning produces no code. If planning shows the story is too big or unclear, it goes back to Pam, not on to a builder.
