---
name: discover
description: Find out whether an idea is worth building before the team plans it. Pia defines the problem and the users, gathers evidence with Sue and Dana, names the riskiest assumption and the cheapest test, and writes an opportunity brief for the human to approve, redirect, or reject. Use when the human has a new idea, a big bet, or a feature request whose value isn't clear, or asks whether something is worth building.
---

# Discover

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Discovery comes before the `spec` and `feature` skills. It's quick for a small idea and deeper for a big bet. It produces an opportunity brief in `.agents/product.md`, and nothing is built.

## Steps

1. **Problem first.** Pia restates the idea as a problem: who has it, what they do today, and why it matters now. If the human asked for a solution, ask what problem it solves.
2. **Evidence.** Pia gathers what's already known: Sue's tickets and feedback, Dana's numbers, Sam's domain notes, and the research log. Where there's no evidence, say so and mark it an assumption.
3. **Research, if needed.** Pia proposes the cheapest way to learn more: user interviews, a survey, a prototype from Frank, or a measurement from Dana. The human approves anything that costs money or needs real users.
4. **Riskiest assumption.** Pia names the one thing that has to be true for this to work, and the cheapest test of it.
5. **Risk and fit.** Rex gives a quick risk read, and Cora flags any personal data or regulation the idea touches.
6. **Opportunity brief.** Pia writes it into `.agents/product.md`, using the template below.
7. **Decide.** Show the human the brief and Pia's recommendation: **build**, **test first**, **park**, or **reject**. Mark it `NEEDS HUMAN DECISION`. Record the decision and the reason in `.agents/product.md` and `.agents/log.md`, so it isn't re-argued.
8. **Next.** If it's a go, Bea writes the requirements, and Pam plans, through the `spec` or `feature` skill. Every story links back to the outcome in the brief.

## Opportunity brief

```
### OPP-001: <title>
Problem:        who has it, how they cope today, evidence
Outcome:        what should change, and the metric that shows it (today -> target)
Assumptions:    what must be true; the riskiest one marked
Test:           the cheapest way to check it, and what result would change our minds
Options:        build | test first | park | reject, with a recommendation
Risks:          RK-ids, and any compliance flags
Decision:       the human's call, date, and reason
```
