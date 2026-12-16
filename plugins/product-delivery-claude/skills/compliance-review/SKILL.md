---
name: compliance-review
description: Check a story, feature, or release against the project's compliance obligations. Cora identifies the personal or regulated data involved, maps it to controls, checks the evidence, and reports gaps for the human to close or accept. Use when work collects, stores, shares, or exposes personal or regulated data, when a release is in a regulated area, when new dependencies are added, or when the human asks whether something is compliant. Cora doesn't give legal advice.
---

# Compliance review

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Cora checks and advises. She doesn't certify compliance and she isn't a lawyer. The human decides whether to close or accept any gap.

## Steps

1. **Scope.** A story, a spec, a branch, or a release. Cora reads `.agents/compliance.md`, `.agents/data.md`, and `.agents/security.md`.
2. **Applicability.** If `.agents/compliance.md` doesn't say which regulations apply, Cora asks the human, and records the answer and who confirmed it, before reviewing anything.
3. **Data.** Cora lists the personal or regulated data involved: what, why, where it's stored, for how long, who can see it, whether consent is needed, and where it's sent. Dave confirms how it's stored.
4. **Controls.** For each applicable requirement, Cora names the control, the owner, and the test or evidence. Missing controls go to the owners as requirements, through Mira.
5. **Dependencies.** Cora checks any new dependency's license against the allowed list. Anything unknown goes to the human.
6. **Evidence.** For a release, Cora follows each control to its proof: a test result, a verification record, a configuration. A control with no evidence is a gap.
7. **Report.** Give the human, most severe first: the requirement, the gap, the risk, and the options. Mark each `NEEDS HUMAN DECISION`. A release in a regulated area waits for Cora's report before the human decides go or no-go.
8. **Record.** Cora updates the controls, the data inventory, the evidence index, and the gaps in `.agents/compliance.md`. Any gap the human accepts is recorded with their name and the date.
