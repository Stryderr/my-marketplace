---
name: feature
description: Take a feature from idea to verified and documented using the team. Pam writes the stories, the right builders build them on a story branch, Terry and Eric test, Seth reviews anything security-relevant, Vera verifies each story, Optimus gates the finished feature, Mira updates the docs and opens the pull request, and the human merges. Use when the human asks the team to build, add, or change a feature.
---

# Feature

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

The input is the human's description of the feature. If it's too vague for Pam to write a story from, ask the human one or two sharp questions first.

## Who's needed

| If the work | Bring in |
| --- | --- |
| involves domain rules | Sam, in depth |
| adds or changes an API, a component boundary, or a contract | Archie, for the contract and an architecture review |
| touches auth, permissions, personal data, input handling, integrations, secrets, dependencies, or infrastructure | Seth |
| changes stored data | Dave |
| has server-side logic | Barry |
| needs UX design, or has web UI | Frank |
| has mobile app screens | Moby |
| is large, new, spans several components, or has unclear requirements | Bea for the requirements, and the `spec` skill before any story is planned |
| is risky, hard to undo, or touches production data | Rex, for a risk review |
| is a new idea, or a big bet whose value is unclear | Pia first, with the `discover` skill |
| collects, stores, shares, or exposes personal or regulated data | Cora, for a compliance review |
| has a user-facing outcome that should be measured | Dana, for the tracking plan |
| has web or mobile UI | Ally, for design review and an accessibility audit |
| changes how people use the product, or has an API others will call | Tress, for the docs |
| changes infrastructure, environments, or the pipeline | Devon |
| is user-facing | Eric |
| (always) | Pam, Sam (a quick domain scan), Archie (the technical plan), Terry, Tress (docs and CHANGELOG), Vera |

## Steps

1. **Discovery, requirements, and spec**: if the idea is new or its value unclear, Pia runs the `discover` skill first, and the human decides whether to go on. If the feature is large, new, or unclear, Bea clarifies the need and writes the requirements. For anything bigger than a story or two, run the `spec` skill, and don't continue until the human approves the spec.
2. **Pam**: create the feature and write its stories through the `tracker` skill, linked to the requirements, the spec, and the outcome. If the work competes with what's in progress, Pam asks where it ranks.
3. **Routing plan**: pick the agents from the table and show the human. Wait for their OK.
4. **Branches**: create `feature/<id>` from main, and a `story/<id>-<short-name>` branch from it for each story. Every agent commits on the branch Mira names. Each accepted story merges into `feature/<id>`.
5. **Risk and compliance**: Rex reviews any story that's risky or hard to undo, and Cora runs the `compliance-review` skill on any story that touches personal or regulated data. Anything needing a risk or a gap accepted goes to the human.
6. **Plan each story** with the plan skill: story points, Sam's domain scan, Archie's technical plan, and Frank, Seth, Dave, Devon, Ally, or Dana where needed. No builder starts until the story is ready.
7. **Build and test, in a loop**: Ally reviews the designs first, if there's UI. Then Dave first if the data model changes, then Barry, Frank, and Moby, in parallel once the contract exists. Devon for any infrastructure or pipeline change. Then Terry covers every acceptance criterion and reviews every unit test the builders wrote; Eric covers the journey if it's user-facing; Dana checks that the tracking events fire. File each failure as a bug through the `tracker` skill, and Mira routes it to its owner. Repeat build and test until every acceptance criterion passes. If a story fails three rounds, Mira must escalate to the human.
8. **Security review**: Seth, if security-relevant.
9. **Code review**: run the `code-review` skill on the story branch, which includes the `consistency-audit` skill for UI. Send each finding to its owner.
10. **Accessibility audit**: Ally runs the `accessibility-audit` skill on the built UI, if there is any.
11. **Verify**: Vera. On a fail, send each problem to its owner, then have Vera verify again from the start.
12. **Accept**: Pam accepts the story, and it merges into `feature/<id>`. Repeat steps 6 to 12 for each story.
13. **Optimization gate**: once every story is accepted, run this once for the whole feature. Optimus reviews the combined diff of `feature/<id>` against main for duplication, dead code, tangled logic, and measured slow spots, against the targets in `.agents/optimization.md`, and confirms behavior is unchanged and the tests are green. On a pass, Optimus comments on the feature and records the result in `.agents/optimization.md`. On a fail, Optimus comments on the affected stories and files a bug for each problem through the `tracker` skill, without fixing anything; those are fixed on a fix branch from `feature/<id>`, go back through steps 7 to 11, and merge into `feature/<id>` again, and then the gate runs again. After three failed gate rounds, Mira must escalate to the human.
14. **Finish**: Tress writes the user-facing docs and the CHANGELOG entry. Then push `feature/<id>`, open a single pull request to main with Vera's records and the gate result linked, log it, and tell the human it's ready to merge.

Throughout, check the comms files about every 10 minutes, answer the team's questions, and keep the human's decisions with the human. For several stories, run them one at a time unless they're independent, and show the human the order.
