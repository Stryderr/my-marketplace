---
name: standards
description: Check a diff or a piece of work against the team's standards constitution and the project's own additions, and report violations without fixing them. Use when the human asks whether work meets the standards, before a commit or push when they want a hygiene check, or as part of a code review.
---

# Standards

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Archie applies the standards. The skill reports; it never fixes. Findings go to the owner of the work through you.

## Steps

1. **Load the rules.** The generic constitution below, plus `.agents/standards.md` if it exists. That file is Archie's, and holds this project's stack-specific additions: linter and formatter rules, naming and layout conventions, commit and branch rules. If it doesn't exist, apply the generic principles only, and say that no project standards are set.
2. **Pick the target.** A diff against main, a branch, or a set of files.
3. **Archie checks each principle** against the target.
4. **Report** each violation as: the principle, the location (`path:line`), and a suggested fix. Rank them by how much each would hurt the next person. Say plainly when the target is clean.
5. **Route the fixes** to the owners. Don't block on style alone: separate what must change from what's merely better.

## The constitution

These apply to every project, whatever the language. A project's `.agents/standards.md` adds to them and never replaces them.

1. **Commit hygiene.** One logical change per commit. A clear, imperative message that says what and why. No "fix stuff", "wip", or "updates".
2. **PR size.** A reviewer can hold the whole change in their head. Split large changes into reviewable slices.
3. **Naming.** Names say what something is or does. No abbreviations that need tribal knowledge.
4. **Testing discipline.** New behavior ships with a test that fails without the change.
5. **No dead code.** Delete code you're certain is unused. Don't comment it out.
6. **No speculative abstraction.** Build for the requirement in front of you, not a hypothetical future one.
7. **Documentation currency.** If a change makes a doc wrong, update the doc in the same change.
8. **Errors at the boundaries.** Validate and handle errors where input enters the system or an external call leaves it, and trust internal code.
9. **Reuse before you build.** Search for an existing implementation before writing a new one, and never leave two copies of the same thing.
