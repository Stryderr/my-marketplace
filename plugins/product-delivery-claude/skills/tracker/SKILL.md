---
name: tracker
description: Where the team's stories and bugs live and how to read and write them, either in local .agents/ files or in Azure DevOps. Use whenever a workflow creates, reads, updates, or moves a story, a feature, or a bug, and when kickoff sets the project's tracker.
---

# Tracker

This workflow belongs to Mira. Run it from a Mira agent session. In Claude Code, start with `claude --agent product-delivery-claude:mira`; in Copilot CLI, start with `copilot --agent mira`; in VS Code, select Mira from the custom agent picker. If another agent is active, ask to switch to Mira before continuing.

Every agent that touches a story, a feature, or a bug follows this skill. It says where the record lives and how to write to it.

## 1. Which mode

Read the `## Tracker` section of `.agents/README.md`. Its `Mode` is `local` or `azure-devops`. No Tracker section means local mode, so projects kicked off before this skill existed keep working.

## 2. Local mode

Stories, milestones, and status live in `.agents/plan.md` (Pam). Bugs live in `.agents/bugs.md` (Terry, and Eric for the ones E2E finds). Follow your own agent file for the format.

## 3. Azure DevOps mode

ADO owns stories, features, and bugs. `.agents/plan.md` and `.agents/bugs.md` shrink to one line that points at the ADO project. Specs, architecture, decisions, security notes, verification records, and optimization results stay in `.agents/`, and the ADO items link to them.

### Setup (Mira, at kickoff)

1. Check that the `az` CLI and its `azure-devops` extension are installed. If not, tell the human the exact install command (`az extension add --name azure-devops`) and wait.
2. The token comes from the `AZURE_DEVOPS_EXT_PAT` environment variable. If it's unset, tell the human how to set it and stop. Never write the token to a file, a log, a comms entry, or a command line.
3. Run `az devops configure --defaults organization=<Organization URL> project=<Project>`, then verify access by listing the project's work item types and board columns with `az boards`.
4. Detect the **Story type** from the work item types: User Story (Agile), Product Backlog Item (Scrum), or Issue (Basic). Show the human what you detected and have them confirm it.
5. Pam proposes the **Status mapping**: ready, building, testing, in optimization, accepted, and done, each mapped to a board column. The human approves it once.
6. Record Mode, Organization URL, Project, Area path, Story type, and Status mapping in the Tracker section of `.agents/README.md`.

### What gets written

- **Create a Feature** work item when a feature is defined.
- **Create the story** as a child of its feature, with the acceptance criteria and the points.
- **Move the card** to the mapped column whenever a story changes state.
- **Add a comment** whenever an agent hands off or Vera records a result: the summary, plus a link to the file in `.agents/`.
- **Create a Bug** linked to the story whenever Terry, Eric, Seth, or Optimus find one, with severity and repro steps. Update its state and add a comment when it is fixed and again when it is verified.
- Create the bug or task before you tell Mira about it, so Mira routes by ID.

### Security bugs

In a public repo or a shared ADO project, put the ID and severity only in the tracker. Seth keeps the details in the gitignored local file, as the `bug` workflow says.

### When a call fails

An ADO call can fail on authentication, the network, permissions, or an unknown column. Stop and tell Mira. Record the failed action in your comms file. Never fall back to writing the local files, because that hides the drift between the two records.
