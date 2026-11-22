---
name: feature
description: Take a feature from idea to verified and documented using the squad. Pam writes the stories, the right builders build them, Terry and Eric test, Seth reviews anything security-relevant, Vera verifies, and Mira updates the docs. Use when the human asks the squad to build, add, or change a feature.
---

# Feature

This workflow is Mira's. If this session isn't running as Mira (`claude --agent squad:mira`), tell the human it's designed for a Mira session and ask whether to go ahead anyway.

The input is the human's description of the feature. If it's too vague for Pam to write a story from, ask the human one or two sharp questions first.

## Who's needed

| If the work | Bring in |
| --- | --- |
| involves domain rules | Sam |
| adds or changes an API, a component boundary, or a contract | Archie |
| touches auth, permissions, personal data, input handling, integrations, secrets, dependencies, or infrastructure | Seth |
| changes stored data | Dave |
| has server-side logic | Barry |
| has UI | Frank |
| is user-facing | Eric |
| (always) | Pam, Terry, Vera |

## Steps

1. **Pam**: write the story or stories with acceptance criteria and add them to the backlog. If the work competes with what's in progress, Pam asks where it ranks.
2. **Sam**: check the stories against the domain, if domain rules are involved.
3. **Plan**: pick the agents from the table and show the human the routing plan. Wait for their OK.
4. **Design**: Archie for the design and contract; Seth for security requirements. Only where the table says they're needed.
5. **Build**: Dave first if the data model changes, then Barry and Frank, in parallel once the contract exists.
6. **Test**: Terry covers every acceptance criterion; Eric covers the journey if it's user-facing.
7. **Security review**: Seth, if security-relevant.
8. **Verify**: Vera. On a fail, send each problem to its owner, then have Vera verify again from the start.
9. **Accept**: Pam accepts the story.
10. **Finish**: write the user-facing docs and the CHANGELOG entry, log it, and tell the human it's done, linking Vera's record.

Throughout, watch the comms files, answer the squad's questions, and keep the human's decisions with the human. For several stories, run them one at a time unless they're independent, and show the human the order.
