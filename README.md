# my-marketplace

A personal marketplace for plugins, skills, and other tools. It publishes platform-specific packages for **Claude Code**, **GitHub Copilot CLI**, and **VS Code Copilot** from one repo.

## Install

**Claude Code**

```
/plugin marketplace add Stryderr/my-marketplace
/plugin install product-delivery-claude@my-marketplace
```

**GitHub Copilot CLI**

```
copilot plugin marketplace add Stryderr/my-marketplace
copilot plugin install product-delivery-copilot@my-marketplace
```

## Layout

```
my-marketplace/
├── .claude-plugin/
│   └── marketplace.json        # Claude marketplace catalog (source of truth)
├── .github/
│   ├── plugin/
│   │   └── marketplace.json    # Copilot marketplace catalog (generated mirror)
│   └── workflows/validate.yml  # CI: checks sync + JSON validity
├── plugins/
│   ├── maker-skills-claude/     # Claude package
│   ├── product-delivery-claude/ # Claude package and source of truth
│   └── product-delivery-copilot/ # Generated Copilot package
├── skills/                     # Standalone skills not yet packaged as plugins
├── scripts/
│   ├── sync-marketplaces.mjs   # Generates the platform-specific Copilot catalog
│   └── sync-product-delivery.mjs # Generates and checks the Copilot package
├── docs/
│   └── adding-a-plugin.md
└── README.md
```

Each client has its own catalog: Claude lists the Claude package, while Copilot lists the Copilot package. Edit `.claude-plugin/marketplace.json`, then run `node scripts/sync-marketplaces.mjs` to regenerate the Copilot catalog.

Product Delivery is published as two separate plugins. The Claude package is the source of truth for shared agents and skills; `node scripts/sync-product-delivery.mjs` generates the Copilot package. CI checks both package outputs. Product Delivery keeps project records in `.agents/`, alongside the standard `.agents/skills/` directory.

## Available plugins

| Plugin | Description |
| ------ | ----------- |
| `product-delivery-claude` | Full product-lifecycle team for Claude Code, from discovery to support and reliability ([details](plugins/product-delivery-claude/README.md)) |
| `maker-skills-claude` | Turns a physical project idea into a finished build: questions, buy list, 3D models, diagrams, code, and coaching at the bench ([details](plugins/maker-skills-claude/README.md)) |
| `product-delivery-copilot` | Full software delivery team for Copilot CLI and VS Code ([details](plugins/product-delivery-copilot/README.md)) |

## Adding a plugin

See [docs/adding-a-plugin.md](docs/adding-a-plugin.md).
