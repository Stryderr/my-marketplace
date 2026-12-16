---
name: support
description: Triage and handle what users tell the team. Sue sorts each ticket or piece of feedback into bug, question, feature request, incident, or how-to, answers from the known-issues list and answer library, and routes the real work: defects to Terry, outages to Sasha, ideas to Pia, doc gaps to Tress. Use when the human passes on a user ticket or complaint, asks to set up support, or asks what users are struggling with.
---

# Support

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Support is where user problems become team knowledge. Strip personal data from everything recorded, and never promise a user anything the human hasn't approved.

## Steps

1. **Set up, if new.** Sue proposes channels, triage rules, and response targets in `.agents/support.md`, with Pia and Cora's input. The human approves them.
2. **Triage each item.** Sue classifies it as a bug, question, feature request, incident, or how-to, with a severity and the evidence. Use an ID, not the user's name or email.
3. **Answer or route.**
   - **Question or how-to**: answer from the known-issues list and the answer library. If it's a docs gap, tell Tress.
   - **Bug**: Sue writes a reproducible report with steps, expected and actual results, platform, and version, and Terry takes it into the `bug` skill.
   - **Incident or outage**: start the `incident` skill with Sasha.
   - **Feature request**: log it in the feedback log for Pia, with how many users asked.
   - **Anything needing a promise, a refund, or a date**: mark it `NEEDS HUMAN DECISION`.
4. **Close the loop.** When a bug is fixed or a doc is updated, Sue updates the known-issues list and the answer library.
5. **Weekly patterns.** Sue reports the top causes of ticket volume, with counts, to Mira, and what fixing each would save.

Support doesn't change code or priorities. It makes sure the people who do hear what users say.
