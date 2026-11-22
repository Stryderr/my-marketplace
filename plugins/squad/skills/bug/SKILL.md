---
name: bug
description: Fix a bug with the squad. Terry reproduces it and writes a failing test, the owner fixes it, Terry re-tests, Seth steps in if it's a security issue, and Vera verifies the fix. Use when the human reports a bug, an error, a regression, or something that doesn't work.
---

# Bug

This workflow is Mira's. If this session isn't running as Mira (`claude --agent squad:mira`), tell the human it's designed for a Mira session and ask whether to go ahead anyway.

1. **Terry**: reproduce it, set the severity, add it to `.squad/bugs.md`, and write a failing test. If Terry can't reproduce it, Terry says what was tried and you ask the human for more detail.
2. **Is it a security issue?** If it could expose data, bypass authentication or permissions, or let input do something it shouldn't, bring in **Seth** to assess it. Keep exploit details out of anything public.
3. **Plan**: the owner comes from Terry's report. Show the human the short routing plan. For a critical bug, tell the human the moment Terry confirms the severity, not at the end.
4. **Owner**: fix it, so the failing test passes, with unit tests for the fix.
5. **Terry**: re-run the failing test and the regression suite, and update the bug's status.
6. **Eric**: re-run the affected journeys, if users would hit it.
7. **Seth**: check the fix, if it was a security issue.
8. **Vera**: verify, and write `.squad/verification/BUG-<n>.md`.
9. **Finish**: add a CHANGELOG entry if users would notice the fix, log it, and tell the human.
