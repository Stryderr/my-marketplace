# Product Delivery for Copilot

A thirteen-agent software delivery team for GitHub Copilot CLI and VS Code, led by Mira. The team covers the lifecycle from project kickoff and planning through implementation, testing, verification, and release.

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

If replacing the former `squad` plugin in Copilot CLI, uninstall it with `copilot plugin uninstall squad` before installing this package. In VS Code, uninstall the old plugin from **Chat: Open Customizations**. The `.squad/` files in your project remain unchanged.

## Team and workflows

The package includes Mira, Pam, Sam, Archie, Seth, Barry, Frank, Moby, Dave, Dale, Terry, Eric, and Vera. Mira coordinates specialists. Workflow skills cover kickoff, planning, features, bugs, verification, questions, releases, status, wrap-up, retrospectives, and archiving.

## Hard-rule hooks

Agent-scoped Copilot hooks enforce two rules for Product Delivery agents when a project has a `.squad/` folder:

- No new UI component without the human's approval.
- Agents do not commit on the protected branch, push to a protected branch, force-push, or merge pull requests.

The guard source is maintained outside the package at `sources/product-delivery/copilot-guard.mjs` and copied into this package by the sync command. Hooks require Node.js 18 or later.

## Shared project data

The team keeps project notes and comms in `.squad/` in the consumer repository. This folder name is intentionally unchanged so existing project records continue to work.

## Maintaining both packages

Edit shared agents and skills in `plugins/product-delivery-claude/`, then run `node scripts/sync-product-delivery.mjs`. CI checks that the generated Copilot agents and skills are current.
