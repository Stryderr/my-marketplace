---
name: code-review
description: Review a diff before it goes to verification. Archie checks correctness, the standards, and architectural fit, Optimus flags simplification and reuse separately, Seth reviews anything security-relevant, and Frank or Moby check UI consistency. Findings are ranked most severe first and nothing is fixed during the review. Use when the human asks to review code, a branch, a diff, or a pull request.
---

# Code review

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

A review looks at the code itself. It's not Vera's verification, which checks that the work is done and the evidence is real. A branch usually gets both: review first, then verify.

## Steps

1. **Target.** The diff of a branch against main, or the pull request the human names. Make sure the agents have stopped committing to it.
2. **Archie, correctness first.** Logic errors, edge cases, off-by-one mistakes, unhandled failure paths, and anything that breaks a contract. Then architectural fit, and the `standards` skill against the diff.
3. **Optimus, in parallel.** Duplication, dead code, and simplification chances, and anything that repeats existing code. These are reported separately and never block the review on their own.
4. **Seth**, if the diff touches authentication, permissions, personal data, input handling, integrations, secrets, dependencies, or infrastructure.
5. **Frank or Moby**, if the diff touches UI: run the `consistency-audit` skill.
6. **Report to the human**, most severe first, in three groups: **must fix** (correctness, security, broken rules), **should fix** (standards, architecture), and **could improve** (Optimus's suggestions). Give each finding as `path:line`, what's wrong, and a suggested fix.
7. **Route the fixes** to the owners, if the human wants them made. Reviewers don't edit the code under review.

Never pad the report. If the diff is clean, say so, and say what you checked.
