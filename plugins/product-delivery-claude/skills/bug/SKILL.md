---
name: bug
description: Fix a bug with the team. Terry reproduces it and writes a failing test, the owner fixes it on a fix branch, Terry re-tests, Seth steps in if it's a security issue, Vera verifies the fix, and Mira opens the pull request for the human to merge. Use when the human reports a bug, an error, a regression, or something that doesn't work.
---

# Bug

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

1. **Branch**: create `fix/BUG-<n>-<short-name>` from main. Every agent commits there.
2. **Terry**: reproduce it, set the severity, file it through the `tracker` skill (`.agents/bugs.md` in local mode), and write a failing test. If it might be a security issue (step 3), post the ID and severity only until Seth clears it, because tracker history keeps whatever is posted. If Terry can't reproduce it, Terry says what was tried and you ask the human for more detail.
3. **Is it a security issue?** If it could expose data, bypass authentication or permissions, or let input do something it shouldn't, bring in **Seth** to assess it. If the repo is public, or the tracker is a shared ADO project, keep the details out of git, the tracker, and the comms files: refer to it by ID only, and Seth tracks the details in a gitignored local file.
4. **Plan**: the owner comes from Terry's report. Show the human the short routing plan. For a critical bug, tell the human the moment Terry confirms the severity, not at the end.
5. **Owner**: find the root cause with the `systematic-debugging` skill and record it in the bug's record in the tracker (see the `tracker` skill), then fix it, so the failing test passes, with unit tests for the fix. A fix that only hides the symptom goes back.
6. **Terry**: re-run the failing test and the regression suite, review the new unit tests, and update the bug's status.
7. **Eric**: re-run the affected journeys, if users would hit it.
8. **Seth**: check the fix, if it was a security issue.
9. **Vera**: verify, and write `.agents/verification/BUG-<n>.md`.
10. **Finish**: have Tress add a CHANGELOG entry if users would notice the fix, push the branch, open the pull request, log it, and tell the human it's ready to merge.
