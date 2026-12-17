# Context Management Guidance Design

## Goal

Make the user's context-management principles available to every Product Delivery agent and workflow skill in both published packages.

## Design

Keep the guidance in one canonical shared source file. Include it in all 13 Claude agent prompts and all 11 Claude workflow skills; the existing sync script will generate the corresponding Copilot agents and skills. The guidance will cover classifying the task before loading more instructions, loading only relevant instructions, discovering tools only when needed, delegating independent research when available, returning concise findings and handoffs, and keeping a compact working summary.

The wording will respect the existing team workflow: role boundaries remain in force, Mira continues to coordinate delegated work, and tightly coupled work is not split across agents. Existing source-of-truth and generated-package conventions remain unchanged.

## Verification

Extend the package synchronization tests to check that the canonical guidance is present in every Claude and generated Copilot agent and skill. Run the package sync in check mode and the focused product-delivery tests.

## Out of scope

- Changing team roles, workflow ownership, or tool permissions.
- Rewriting unrelated agent or skill instructions.
- Adding context-management guidance to marketplace consumers or repository contributors outside the Product Delivery packages.
