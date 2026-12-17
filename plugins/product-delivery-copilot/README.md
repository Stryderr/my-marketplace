# Product Delivery for Copilot

A software delivery team for GitHub Copilot CLI and VS Code, led by Mira. The team covers the lifecycle from project kickoff, requirements, and planning through implementation, testing, verification, release, and documentation.

## Install

GitHub Copilot CLI:

```text
copilot plugin marketplace add Stryderr/my-marketplace
copilot plugin install product-delivery-copilot@my-marketplace
```

VS Code: Open **Chat: Open Customizations**, choose **Browse**, add `Stryderr/my-marketplace` under **Configure Marketplaces**, then install `product-delivery-copilot`.

Start a Copilot CLI session with Mira:

```text
copilot --agent mira
```

In VS Code, select **Mira** from the custom agent picker. Copilot CLI skills can be invoked by name, such as `/kickoff`; in VS Code, use `/product-delivery-copilot:kickoff`.

For projects with existing Product Delivery records, use the kickoff migration steps to move them into `.agents/` without overwriting conflicting files. Preserve `.agents/skills/`.

## Team and workflows

The package includes Mira, Pia, Pam, Sam, Bea, Archie, Enzo, Seth, Rex, Cora, Barry, Frank, Moby, Dave, Devon, Terry, Eric, Ally, Vera, Rhea, Sasha, Sue, Optimus, Tress, and Dana. Mira coordinates specialists. Workflow skills cover discovery, kickoff, planning, specs, features, bugs, incidents, support, code review, standards, consistency and accessibility audits, compliance reviews, systematic debugging, verification, questions, releases, status, wrap-up, retrospectives, and archiving. The advisory session-start and commit-message hooks are Claude Code only.

## Hard-rule hooks

Agent-scoped Copilot hooks enforce two rules for Product Delivery agents when a project has an `.agents/` folder:

- No new UI component without the human's approval.
- Agents do not commit on the protected branch, push to a protected branch, force-push, or merge pull requests.

The guard source is maintained outside the package at `sources/product-delivery/copilot-guard.mjs` and copied into this package by the sync command. Hooks require Node.js 18 or later.

## Shared project data

The team keeps project notes and comms in `.agents/` in the consumer repository. This shares the standard agent-customization root while leaving `.agents/skills/` untouched.

## Maintaining both packages

Edit shared agents and skills in `plugins/product-delivery-claude/`, then run `node scripts/sync-product-delivery.mjs`. CI checks that the generated Copilot agents and skills are current.
