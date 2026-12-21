---
name: incident
description: Run an incident from alert to postmortem. Sasha declares and contains it, the right owner fixes the cause through the bug flow, Sue handles user communication drafts, Seth leads if it's a security incident, and Sasha writes a blameless postmortem with owned follow-ups. Use when production is down or degraded, an alert fired, users report a serious outage, or the human asks for a postmortem.
---

# Incident

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

An incident is anything that hurts users in production right now. Speed matters more than process, but every step is written down as it happens in `.agents/incidents/<id>.md`.

Nobody changes production without the human's explicit go, and auto mode is not a go. During an incident, bring the human the decision and your recommendation straight away.

## Steps

1. **Declare.** Sasha opens `.agents/incidents/<id>.md`, sets a severity from `.agents/reliability.md`, and states the impact: who, what, since when. Tell the human now.
2. **Security check.** If it could be a breach, or exposes data or access, bring in Seth to lead. Keep details out of git if the repo is public, as in the `bug` skill.
3. **Contain.** Sasha, with Devon, proposes the fastest safe way to stop the harm: roll back, turn off a feature, scale up, or fail over. The human decides, and Devon acts only after the human's go. Check that it worked.
4. **Communicate.** Sue drafts the user-facing message and Tress polishes it. Mira gives the draft to the human. Nobody posts publicly without the human's OK. Update on a stated cadence.
5. **Diagnose.** Once users are no longer hurting, find the cause with the `systematic-debugging` skill. The owner records the root cause with evidence.
6. **Fix.** Raise a bug with Terry and run the `bug` skill for the real fix. Mark the incident `recovered` when users are back to normal, and `closed` only after the fix is verified.
7. **Postmortem**, within two working days, written by Sasha, blameless: impact, timeline, root cause, what went well, what didn't, and follow-ups with an owner and a due date each. Dana supplies the numbers.
8. **Follow through.** Add the follow-ups to the backlog through Pam (`.agents/plan.md` in local mode; see the `tracker` skill). Update the runbook that failed or was missing. Vera verifies that the follow-ups were done. Add the incident to the index in `.agents/reliability.md`.

## Incident record

```
# INC-007: <title>
Severity: sev1 | sev2 | sev3     Status: open | contained | recovered | closed
Started: <time>   Detected by: alert | user | team   Contained: <time>   Recovered: <time>
## Impact           who, what, how many, how long
## Timeline         | time | what we saw or did |
## Root cause       with evidence
## What went well / what didn't
## Follow-ups       | action | owner | due | status |
```
