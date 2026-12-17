---
name: consistency-audit
description: Check that new components and patterns in a diff match their existing equivalents in the codebase, and flag drift with specific before-and-after comparisons. Frank audits web UI, Moby audits mobile UI, and Archie audits code patterns. Use when the human asks whether something is consistent with the rest of the product, or as part of a code review of UI changes.
---

# Consistency audit

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Consistency is a rule here: one component library, one color scheme, one way to do each common thing. The `component-guard` hook blocks new component files that aren't approved. This audit catches the drift that hook can't see, such as a screen that uses an approved component in a new way, or code that solves a solved problem differently.

## Steps

1. **Pick the owner.** Frank for web UI, Moby for mobile UI, Archie for non-UI code patterns such as error handling, data access, and API shape.
2. **Find the equivalents.** For each component or pattern in the diff, find its existing equivalent in the codebase. Use `.agents/frontend.md` or `.agents/mobile.md` for the component paths and approved components.
3. **Compare** behavior, naming, and, for UI, the visual treatment: spacing, color tokens, states, and accessibility.
4. **Flag drift** as a specific before-and-after: "the order list uses `<Table dense>` (`src/orders/List.tsx:14`); the new invoice list builds its own rows (`src/invoices/List.tsx:22`)". Never a general impression.
5. **Separate** intentional divergence, where a documented reason exists, from accidental drift. Accidental drift goes back to the builder. Intentional divergence that isn't documented goes to the owner of `.agents/frontend.md`, `.agents/mobile.md`, or `.agents/architecture.md` to record.
6. **Report** to the human, most severe first. A new component the human hasn't approved is always `NEEDS HUMAN DECISION`.
