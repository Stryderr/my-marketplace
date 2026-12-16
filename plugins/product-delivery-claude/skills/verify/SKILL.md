---
name: verify
description: Run Vera's independent verification on demand for a story, a bug fix, or a release. Vera re-runs everything and checks the acceptance criteria, the definition of done, the handoff claims, and the team's rules, then gives a pass, pass with notes, or fail. Also how to ask Vera to check non-code work such as Sam's notes, Archie's ADRs, or Pam's stories. Use when the human asks to verify, double-check, or confirm that something is really done.
---

# Verify

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

1. **Pick the target**: a story ID, a bug ID, or a release. If the human's request is ambiguous, ask which.
2. **Make sure the work has stopped.** If agents are still committing to that branch, wait for them to finish, or tell the human what's still running.
3. **Vera**: verify from the current code on the branch, following her file, and write `.agents/verification/<id>.md`.
4. **Report**: give the human the verdict with a link to the record. On a fail, list each problem with its owner, and offer to route the fixes through the feature or bug flow.

## Non-code work

Vera checks non-code work only when asked, and this is how to ask. Name what to check:

- **Sam's notes**: do the sources exist, and do they say what the notes claim?
- **Archie's ADRs and architecture**: do they match what was actually built?
- **Pam's stories**: is every acceptance criterion testable as written?
- **Specs** (`.agents/specs/`): every requirement testable, nothing contradicting anything else, no placeholders, no scope creep, and no ambiguity a builder would have to guess at.
- **Tress's docs**: do the documented commands and examples actually run and give the output the docs say?

Vera records the result in `.agents/verification/` the same way, as pass, pass with notes, or fail.
