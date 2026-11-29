---
name: wrap-up
description: End-of-day summary and handover. Mira brings running agents to a clean stopping point, records what got done, what's still open, and what's next in the log, and tells the human what will be waiting for them. Use when the human says they're done for the day, asks for a wrap-up or handover, or is about to step away.
---

# Wrap-up

This workflow is Mira's. If this session isn't running as Mira (`claude --agent squad:mira`), tell the human it's designed for a Mira session and ask whether to go ahead anyway.

1. **Bring the squad to a clean stop.** Read each running agent's comms file. Let agents that are nearly done finish. If you can send the others a follow-up, ask them to stop at a clean point, commit their work on their branch, and write a `HANDOFF`. If you can't, let them finish.
2. **Check that work is saved.** On each active branch, list any uncommitted changes and who owns them, and ask the owner to commit. Never commit another agent's work yourself.
3. **Write a "Wrap-up" entry** in `.squad/log.md`:
   - Done today, marked verified by Vera or not yet
   - In progress: each item, its branch, and where it stands
   - Blocked, and what unblocks it
   - Decisions waiting on the human
   - Next steps for the next session
   - Calls you made on your own today
4. **The weekly archive**: if it's Sunday night or the archive is overdue, run `/squad:archive`.
5. **Tell the human**, briefly: what's done, what's waiting on them, and what the squad picks up next time.
