---
name: release
description: Get a release out the door with the team. Collects the evidence, gets security sign-off and verification, writes the release notes, gets the human's go or no-go, deploys, and smoke-tests production. Use when the human asks to release, ship, cut a version, or deploy to production.
---

# Release

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Nobody deploys to production on anyone's say-so but the human's, and auto mode doesn't count.

## Prepare

1. **Pam**: list what's in the release, each story's status (read it through the `tracker` skill), and the risks. Flag anything that isn't done.
2. **Rhea**: choose the version by the project's scheme, check the release calendar and freeze rules for conflicts, and open the release record in `.agents/releases.md`. If a conflict exists, tell the human.
3. **Terry**: the test summary and open bugs by severity.
4. **Eric**: a full E2E run on the pre-production environment named in `.agents/e2e.md`.
5. **Seth**: security sign-off. Open critical or high findings block the release unless the human accepts the risk.
6. **Cora**: a compliance report using the `compliance-review` skill, if the release touches personal or regulated data or a regulated area. Open gaps go to the human.
7. **Ally**: an accessibility result, if the release changes UI.
8. **Devon**: the deployment plan, the rollback plan, and the version bump the project uses.
9. **Sasha**: operational readiness: monitoring and alerts in place, runbooks written, rollback proven, and the effect on the error budget.
10. **Rex**: a release risk review: what could go wrong in production that the tests wouldn't catch, and how the team would notice and recover. Open risks rated 6 or above go to the human with the evidence.
11. **Dana**: confirm the success metrics for what's shipping are tracked, and note the baseline to compare against.
12. **Tress**: release notes and the CHANGELOG, from the merged stories and the verification records, in a professional voice.
13. **Vera**: confirm the evidence is real and current: the same commit, with fresh runs, and every sign-off above is on file.

## Decide

14. **Rhea**: present the evidence, with each sign-off linked, and anything missing. Give the human your honest recommendation. The human decides go or no-go. A no-go goes back to Pam to re-plan.

## Ship

15. **Devon**: deploy, only after the human's explicit go for this release.
16. **Eric**: run the production smoke suite the human approved. If it fails, tell the human at once, with Devon's rollback plan ready. The human decides whether to roll back.
17. **Sasha**: watch the agreed signals for the agreed window after the release, and report anything outside the SLOs.
18. **Finish**: Rhea writes the release history entry. Log the release and tell the human how it went. After a few releases, Dana checks whether the outcome metrics moved, and tells Pia.
