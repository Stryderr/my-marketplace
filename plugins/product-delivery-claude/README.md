# Product Delivery for Claude Code

A software delivery team led by Mira. The agents cover the lifecycle from project kickoff, requirements, and planning through implementation, testing, verification, release, support, and reliability. Project notes and comms live in `.agents/` in the consumer repository.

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

The team, by stage of the lifecycle:

| Stage | Agents |
| --- | --- |
| Lead | Mira |
| Discover and define | Pia (product manager), Pam (project manager), Sam (domain expert), Bea (business analyst) |
| Design | Archie (architect), Enzo (enterprise architect), Seth (security), Rex (risk), Cora (compliance and privacy) |
| Build | Barry (backend), Frank (frontend and UX), Moby (mobile), Dave (data), Devon (DevOps) |
| Test and verify | Terry (QA), Eric (end-to-end), Ally (accessibility), Vera (verification) |
| Release and operate | Rhea (release manager), Sasha (reliability), Sue (support) |
| Improve and learn | Optimus (refactoring and performance), Tress (technical writer), Dana (analytics) |

Mira coordinates the specialists. Workflow skills cover discovery, kickoff, planning, specs, features, bugs, incidents, support, code review, standards, consistency and accessibility audits, compliance reviews, systematic debugging, verification, questions, releases, status, wrap-up, retrospectives, and archiving.

## Choosing a tracker

At kickoff you choose where stories, bugs and docs live: local `.agents/` files (the default), or Azure DevOps. For Azure DevOps the team asks for your organization URL and project, then records stories, bugs, comments and board moves there. It needs the `az` CLI with the `azure-devops` extension and a personal access token in the `AZURE_DEVOPS_EXT_PAT` environment variable. The token is never written to a file. The `tracker` skill has the details.

## Features and the optimization gate

A feature works on a `feature/<id>` branch, with a `story/<id>` branch for each story. Each story loops through build and test until its acceptance criteria pass, then is verified and accepted. When every story is accepted, Optimus reviews the combined diff once. On a pass, Mira opens a single pull request to main. On a fail, Optimus files bugs and the work goes back through build and test.

## Hooks

Two hooks enforce hard rules for Product Delivery agents: no new UI component without the human's approval, and no commits, pushes, force-pushes, or merges on main. Two more are advisory only and never block: a session-start orientation, and commit-message and pre-push reminders from the `standards` skill. All of them do nothing in a project without `.agents/`.

## Shared project data

The plugin uses `.agents/` in each consumer repository for its project brief, plans, architecture, security and testing notes, comms, and verification records. It shares that root with the standard `.agents/skills/` directory and never replaces or manages that skills subtree.

## Maintaining both packages

Edit the Claude agents and skills in this package, then run `node scripts/sync-product-delivery.mjs`. The command generates the Copilot package and its platform-specific agent hooks. CI runs the same command in check mode to detect drift.
