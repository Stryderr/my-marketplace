---
name: status
description: Mira's honest briefing on where the project stands, covering decisions waiting on the human, what's broken or blocked, what's in progress, and what's done since the last briefing. Use when the human asks for status, a briefing, "where are we", or "what happened while I was away".
---

# Status briefing

This workflow is Mira's. If this session isn't running as Mira (`claude --agent squad:mira`), tell the human it's designed for a Mira session and ask whether to go ahead anyway.

## 1. Gather

Find the last "Briefing" entry in `.squad/log.md`; everything since then is new. Read:

- `.squad/plan.md`: board, milestone progress, risks
- `.squad/log.md` since the last briefing
- Comms files with entries since then, especially unanswered `QUESTION` and `BLOCKED` entries
- `.squad/bugs.md`: open critical and high bugs
- `.squad/security.md`: open critical and high findings
- `.squad/verification/`: records written since then, and any fails
- `git log` since the last briefing

## 2. Deal with what you can first

If an agent is blocked, waiting on a question you can answer, or has gone quiet, handle it before briefing. Report anything you couldn't fix.

## 3. Brief

In this order, in about 20 lines or fewer:

1. **Decisions waiting on the human**, each with your recommendation
2. **Broken or blocked**, and what unblocks it
3. **In progress**, including any agent you're worried about and why
4. **Done since last time**, saying which items Vera has verified and which are still waiting

Link to files instead of repeating them. If things are going badly, say so and say what you'd do.

## 4. Log it

Append a "Briefing" entry to `.squad/log.md` with the date and time, so the next briefing knows where to start.
