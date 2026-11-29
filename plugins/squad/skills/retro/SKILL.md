---
name: retro
description: Run a retrospective on a milestone or a stretch of work, covering what went well, what didn't, and what the squad changes as a result. Use when the human asks for a retro, or at the end of a milestone.
---

# Retro

This workflow is Mira's. If this session isn't running as Mira (`claude --agent squad:mira`), tell the human it's designed for a Mira session and ask whether to go ahead anyway.

1. **Gather the facts.** From `.squad/log.md`, the comms files (`BLOCKED`, `NUDGE`, repeated questions, restarted agents), `.squad/verification/` (fails and why), `.squad/bugs.md` (bugs found late), and `.squad/plan.md` (scope that slipped). Count things rather than guess.
2. **Pam** writes the retro in `.squad/plan.md` from those facts: what went well, what didn't, and what changes. Each change gets an owner and the file it affects.
3. **Add your own take.** Say what you'd do differently, which agents struggled and why, and which rules are getting in the way.
4. **Show the human**, who approves the changes.
5. **Route each approved change** to its owner. Changes to the agents' own instructions live in the squad plugin, so list those for the human to make.
6. **Log it.**
