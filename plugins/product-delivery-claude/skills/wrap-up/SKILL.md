---
name: wrap-up
description: End-of-day summary and handover. Mira brings running agents to a clean stopping point, records what got done, what's still open, and what's next in the log, and tells the human what will be waiting for them. Use when the human says they're done for the day, asks for a wrap-up or handover, or is about to step away.
---

# Wrap-up

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

1. **Bring the team to a clean stop.** Read each running agent's comms file. Let agents that are nearly done finish. If you can send the others a follow-up, ask them to stop at a clean point, commit their work on their branch, and write a `HANDOFF`. If you can't, let them finish.
2. **Check that work is saved.** On each active branch, list any uncommitted changes and who owns them, and ask the owner to commit. Never commit another agent's work yourself.
3. **Write a "Wrap-up" entry** in `.agents/log.md`:
   - Done today, marked verified by Vera or not yet
   - In progress: each item, its branch, and where it stands
   - Blocked, and what unblocks it
   - Decisions waiting on the human
   - Next steps for the next session
   - Calls you made on your own today
4. **The weekly archive**: if it's Sunday night or the archive is overdue, run the archive skill.
5. **Tell the human**, briefly: what's done, what's waiting on them, and what the team picks up next time.
