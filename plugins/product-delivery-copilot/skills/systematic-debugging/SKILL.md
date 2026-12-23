---
name: systematic-debugging
description: The method for fixing a defect by its root cause instead of its symptom. Reproduce it, investigate, form and test a hypothesis, make the smallest fix, and add a regression test. Used by Terry and the owner during the bug skill, and by any agent chasing a failing test or an unexpected result. Use when something is broken and the cause isn't known.
---

# Systematic debugging

Whoever is chasing the defect follows this method: Terry to reproduce, the owner to fix. In the `bug` skill, the owner records the root cause in the bug's record (see the `tracker` skill; `.agents/bugs.md` in local mode) before the fix is considered done.

1. **Reproduce it reliably** before touching any code. Find the smallest input or sequence that triggers it, and write it down. If you can't reproduce it, say what you tried and stop: don't guess at a fix.
2. **Investigate.** Gather the logs, the stack trace, the failing input, and what changed recently (`git log`, `git bisect`). Read the code on the failing path.
3. **Form a hypothesis** about the root cause, as one specific sentence. Then try to prove it wrong: add a log line, write a small test, check the data. Don't fix anything until the hypothesis survives.
4. **Check how far it goes.** Look for the same cause elsewhere. A bug in one caller is often a bug in all of them.
5. **Make the smallest fix** that addresses the root cause. If you catch yourself special-casing the symptom, or adding a retry or a try/catch to hide it, the cause isn't found yet.
6. **Add a regression test** that fails without the fix and passes with it.
7. **Report with evidence**: the root cause, the fix, the test, and the output showing it passes.

If two attempts fail, or you're guessing, mark it `BLOCKED` in your comms file instead of grinding.
