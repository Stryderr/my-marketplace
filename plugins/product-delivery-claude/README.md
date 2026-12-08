# Product Delivery for Claude Code

A thirteen-agent software delivery team led by Mira. The agents cover the lifecycle from project kickoff and planning through implementation, testing, verification, and release. Project notes and comms remain in `.squad/` in the consumer repository.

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

If replacing the former `squad` plugin, uninstall it with `/plugin uninstall squad@my-marketplace` before installing this package. The `.squad/` files in your project remain unchanged.

## Team and workflows

The package includes Mira, Pam, Sam, Archie, Seth, Barry, Frank, Moby, Dave, Dale, Terry, Eric, and Vera. Mira coordinates specialists and the workflow skills cover kickoff, planning, features, bugs, verification, questions, releases, status, wrap-up, retrospectives, and archiving.

## Shared project data

The plugin continues to use `.squad/` in each consumer repository for its project brief, plans, architecture, security and testing notes, comms, and verification records. This directory is intentionally unchanged so existing Product Delivery project records remain usable.

## Maintaining both packages

Edit the Claude agents and skills in this package, then run `node scripts/sync-product-delivery.mjs`. The command generates the Copilot package and its platform-specific agent hooks. CI runs the same command in check mode to detect drift.
