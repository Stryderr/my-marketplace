# Product Delivery for Claude Code

A thirteen-agent software delivery team led by Mira. The agents cover the lifecycle from project kickoff and planning through implementation, testing, verification, and release. Project notes and comms live in `.agents/` in the consumer repository.

## Install

```text
/plugin marketplace add Stryderr/my-marketplace
/plugin install product-delivery-claude@my-marketplace
```

Start a session with Mira:

```text
claude --agent product-delivery-claude:mira
```

Workflow skills use the `/product-delivery-claude:<skill>` namespace.

For projects with existing Product Delivery records, use the kickoff migration steps to move them into `.agents/` without overwriting conflicting files. Preserve `.agents/skills/`.

## Team and workflows

The package includes Mira, Pam, Sam, Archie, Seth, Barry, Frank, Moby, Dave, Devon, Terry, Eric, and Vera. Mira coordinates specialists and the workflow skills cover kickoff, planning, features, bugs, verification, questions, releases, status, wrap-up, retrospectives, and archiving.

## Shared project data

The plugin uses `.agents/` in each consumer repository for its project brief, plans, architecture, security and testing notes, comms, and verification records. It shares that root with the standard `.agents/skills/` directory and never replaces or manages that skills subtree.

## Maintaining both packages

Edit the Claude agents and skills in this package, then run `node scripts/sync-product-delivery.mjs`. The command generates the Copilot package and its platform-specific agent hooks. CI runs the same command in check mode to detect drift.
