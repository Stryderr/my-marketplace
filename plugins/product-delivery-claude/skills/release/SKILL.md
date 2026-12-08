---
name: release
description: Get a release out the door with the team. Collects the evidence, gets security sign-off and verification, writes the release notes, gets the human's go or no-go, deploys, and smoke-tests production. Use when the human asks to release, ship, cut a version, or deploy to production.
---

# Release

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Nobody deploys to production on anyone's say-so but the human's, and auto mode doesn't count.

## Prepare

1. **Pam**: list what's in the release, each story's status, and the risks. Flag anything that isn't done.
2. **Terry**: the test summary and open bugs by severity.
3. **Eric**: a full E2E run on the pre-production environment named in `.agents/e2e.md`.
4. **Seth**: security sign-off. Open critical or high findings block the release unless the human accepts the risk.
5. **Devon**: the deployment plan, the rollback plan, and the version bump the project uses.
6. **Vera**: confirm the evidence is real and current: the same commit, with fresh runs.
7. **Mira**: release notes and the CHANGELOG, in a professional voice.

## Decide

8. Present the evidence to the human with your honest recommendation. The human decides go or no-go. A no-go goes back to Pam to re-plan.

## Ship

9. **Devon**: deploy, only after the human's explicit go for this release.
10. **Eric**: run the production smoke suite the human approved. If it fails, tell the human at once, with Devon's rollback plan ready. The human decides whether to roll back.
11. **Finish**: log the release and tell the human how it went.
