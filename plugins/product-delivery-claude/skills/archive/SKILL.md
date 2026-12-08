---
name: archive
description: the team's weekly comms archive. Summarizes each agent's comms for the week into .agents/comms/summaries/, moves the week's entries unchanged into .agents/comms/archive/, and leaves each live comms file short. Due every Sunday night, or at the first session after a missed Sunday. Use when the weekly archive is due, or when the human asks to archive or tidy the comms files.
---

# Weekly comms archive

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

## When it's due

Every Sunday night. If the last "Comms archived" entry in `.agents/log.md` is older than the most recent Sunday, it's overdue: run it at the start of the next session. Wait until no agents are working, so nobody is writing to a comms file while you move entries.

## Steps

1. **Branch**: create `Product Delivery/comms-<YYYY>-W<ww>` from main, using the ISO week (`date +%G-W%V`).
2. **For each `.agents/comms/<agent>.md`** with entries from the week:
   1. **Summarize** into `.agents/comms/summaries/<agent>-<YYYY>-W<ww>.md`: the tasks given, what got done, questions and their answers, what blocked the agent and how it was resolved, human decisions, and anything still open. Keep it under about 60 lines, and link the archive file.
   2. **Archive**: move the week's entries, exactly as written, into `.agents/comms/archive/<agent>-<YYYY>-W<ww>.md`.
   3. **Keep open threads live.** A `QUESTION` without an `ANSWER`, or a `BLOCKED` that isn't resolved, stays in the live file.
   4. **Point the way.** Under the live file's header, update one line: `Latest summary: summaries/<agent>-<YYYY>-W<ww>.md · Archive: archive/`.
3. **Log** a "Comms archived for <YYYY>-W<ww>" entry in `.agents/log.md`.
4. **Commit** the summaries, archives, and trimmed live files on the branch, push it, and open a pull request for the human to merge.

## Rules

- Nothing is ever deleted. Every entry ends up in either the live file or the archive, word for word.
- This is the only time entries leave a live comms file.
- Summaries are for people catching up. Write them plainly, and in a professional voice.
