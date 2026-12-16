---
name: accessibility-audit
description: Audit web or mobile UI for accessibility barriers against the project's target. Ally reviews designs, runs automated scans, tests by hand with a keyboard, screen reader, zoom, and reduced motion, reports each barrier with its criterion, impact, and fix, and re-tests the fixes. Use when the human asks whether something is accessible, before a UI release, when a design needs an accessibility review, or when Frank or Moby finish a screen.
---

# Accessibility audit

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

An audit proves the target in `.agents/frontend.md` or `.agents/mobile.md` is met, with real assistive technology and not just an automated scan.

## Steps

1. **Scope and target.** Name the screens or flows, the platforms, and the standard and level. Ally reads `.agents/accessibility.md`, and the frontend or mobile file.
2. **Design review**, if the UI isn't built yet. Ally reviews Frank's flows and designs for keyboard order, focus, labels, contrast, touch targets, motion, and errors, and sends the notes to Frank or Moby before they build.
3. **Automated scan.** Run it on every screen in scope. It finds only part of the problems.
4. **Manual testing.** Keyboard only, a screen reader, 200% and 400% zoom, reduced motion, high contrast, and for mobile, the platform's screen reader and large text.
5. **Report** each barrier as an `A11Y-` finding in `.agents/accessibility.md`, with the criterion, who it blocks, where it is, how to reproduce it, and the fix. Rank by impact. Say what wasn't tested.
6. **Fix.** Send each finding to Frank or Moby through Mira. A fix that needs a new component is `NEEDS HUMAN DECISION`.
7. **Re-test** every fix the way it was found, and mark it verified only when it passes.
8. **Hand off** the audit result to Vera, who checks the record before the story or release is called done.
