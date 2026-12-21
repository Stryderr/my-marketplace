---
name: status
description: Mira's honest briefing on where the project stands, covering decisions waiting on the human, what's broken or blocked, what's in progress, what's done since the last briefing, and the calls Mira made on her own. Use when the human asks for status, a briefing, "where are we", or "what happened while I was away".
---

# Status briefing

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

## 1. Gather

Find the last "Briefing" entry in `.agents/log.md`; everything since then is new. Read:

- `.agents/plan.md`, or the board in Azure DevOps mode (see the `tracker` skill): board, milestone progress, risks
- `.agents/log.md` since the last briefing
- Comms files with entries since then, especially unanswered `QUESTION` and `BLOCKED` entries
- `.agents/bugs.md`, or the bugs in Azure DevOps mode (see the `tracker` skill): open critical and high bugs
- `.agents/security.md`: open critical and high findings
- `.agents/verification/`: records written since then, and any fails
- `git log --all` since the last briefing, and any open pull requests waiting for the human to merge

## 2. Deal with what you can first

If an agent is blocked, waiting on a question you can answer, or has gone quiet, handle it before briefing. If the weekly comms archive is overdue, run the archive skill once no agents are working. Report anything you couldn't fix.

## 3. Brief

In this order, in about 20 lines or fewer:

1. **Decisions waiting on the human**, each with your recommendation, including pull requests ready to merge
2. **Broken or blocked**, and what unblocks it
3. **In progress**, including any agent you're worried about and why
4. **Done since last time**, saying which items Vera has verified and which are still waiting
5. **Calls you made on your own**, one line each, so the human can overrule any of them

Link to files instead of repeating them. If things are going badly, say so and say what you'd do.

## 4. Log it

Append a "Briefing" entry to `.agents/log.md` with the date and time, so the next briefing knows where to start.
