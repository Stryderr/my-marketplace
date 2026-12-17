---
name: spec
description: Write and approve a spec before a larger or riskier feature is planned. Bea pins down the requirements, Archie proposes approaches, Pam writes the spec, Rex reviews the risk, Vera reviews the spec for gaps, and the human approves it before any story is planned. Use when the human asks for a spec or design doc, or when a feature is new, crosses several components, or has unclear requirements.
---

# Spec

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

A spec is the written agreement on what's being built and how, made before anyone plans or builds. Use it when a feature is new, spans several components, touches domain rules, or has requirements nobody has pinned down. Skip it for small stories and bugs: the story's acceptance criteria and Archie's technical plan are enough.

The spec goes in `.agents/specs/<id>.md`, owned by Pam. Nothing is planned or built until the human approves it.

## Steps

1. **Requirements.** Bea clarifies the need with the human, one question at a time through you, and writes the requirements into `.agents/requirements.md`. Sam is brought in for domain rules.
2. **Approaches.** Archie proposes two or three, each with trade-offs, and recommends one. If `.agents/enterprise.md` exists, Enzo says whether each fits the guardrails. The human picks. Mark it `NEEDS HUMAN DECISION`.
3. **Write.** Pam writes the spec from the chosen approach, using the template below. No placeholders, no "TBD".
4. **Risk.** Rex reviews the spec and adds to `.agents/risks.md`. Serious risks go to the human with the spec.
5. **Review.** Vera reviews the spec, as for any non-code work (see the `verify` skill): every requirement testable, nothing contradicting anything else, no placeholders, no scope creep, no ambiguity a builder would have to guess at. Send each problem to its owner, then have Vera review again.
6. **Approval.** Give the human the spec, Rex's risks, and Vera's verdict. The human approves, changes, or rejects it. Record the decision in the spec and in `.agents/log.md`.
7. **Next.** Once approved, run the `plan` skill for each story the spec produces. Stories link back to the spec and to the requirements they deliver.

## Spec template

```
# Spec <id>: <title>
Status: draft | in review | approved by human, date | superseded
## Purpose          the problem, who has it, why now
## Requirements     R-ids from .agents/requirements.md that this delivers
## Out of scope     what this deliberately doesn't do
## Approach         the chosen approach, and the alternatives that were rejected, with why
## Design           components, data flow, interfaces and contracts, data changes
## Errors           how each failure is handled, and what the user sees
## Testing          how each requirement will be shown to work, including the unhappy paths
## Risks            RK-ids from .agents/risks.md
## Open questions   must be empty before approval
```

If the approved spec has to change, Pam amends it, Vera re-reviews the change, and the human approves it again.
