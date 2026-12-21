---
name: retro
description: Run a retrospective on a milestone or a stretch of work, covering what went well, what didn't, and what the team changes as a result. Use when the human asks for a retro, or at the end of a milestone.
---

# Retro

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

1. **Gather the facts.** From `.agents/log.md`, the comms files (`BLOCKED`, `NUDGE`, repeated questions, restarted agents), `.agents/verification/` (fails and why), `.agents/bugs.md` (bugs found late), and `.agents/plan.md` (scope that slipped); in Azure DevOps mode, read the bugs and stories from the tracker. Count things rather than guess.
2. **Pam** writes the retro in `.agents/plan.md` from those facts (in Azure DevOps mode, read the stories and bugs through the `tracker` skill and link the retro from the milestone): what went well, what didn't, and what changes. Each change gets an owner and the file it affects.
3. **Add your own take.** Say what you'd do differently, which agents struggled and why, and which rules are getting in the way.
4. **Show the human**, who approves the changes.
5. **Route each approved change** to its owner. Changes to the agents' own instructions live in the team plugin, so list those for the human to make.
6. **Log it.**
