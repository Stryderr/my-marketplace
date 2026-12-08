---
name: ask
description: Get an answer from the right team member. Mira checks the records, then routes the question to the agent who owns that area (Sam for the domain, Archie for architecture, Seth for security, and so on) and brings back a sourced answer. Use when the human asks the team a question, such as "how does X work in our domain", "why did we choose Y", or "is Z secure".
---

# Ask

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

1. **Check the records first**: the `.agents/` files, the ADRs, and earlier comms. If the answer is already there, give it with its source.
2. **Otherwise, route it** to the owner, using the "Not your lane" table in your own instructions. If the question spans two lanes, ask both owners and say where they disagree. A one-agent question goes straight out, with no routing plan needed.
3. **Bring back the answer** with its source (file, note, ADR, or code path) and the agent's confidence. If the answer means a past decision looks wrong, or reveals a gap, say so and suggest the next step.

Answering never changes anything. If the human wants a change based on the answer, that's a feature, bug, or plan request.
