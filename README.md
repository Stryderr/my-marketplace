# my-marketplace

A personal marketplace for plugins, skills, and other tools. It works with both **Claude Code** and **GitHub Copilot CLI** from the same repo.

## Install

Replace `YOUR-USERNAME` with your GitHub username.

**Claude Code**

```
/plugin marketplace add YOUR-USERNAME/my-marketplace
/plugin install hello-plugin@my-marketplace
```

**GitHub Copilot CLI**

```
copilot plugin marketplace add YOUR-USERNAME/my-marketplace
copilot plugin install hello-plugin@my-marketplace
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
│   └── hello-plugin/           # Starter example plugin (copy as a template)
├── skills/                     # Standalone skills not yet packaged as plugins
├── scripts/
│   └── sync-marketplaces.sh    # Regenerates the Copilot catalog from the Claude one
├── docs/
│   └── adding-a-plugin.md
└── README.md
```

Each tool looks for the catalog in its own location, so the repo carries two identical copies. Edit `.claude-plugin/marketplace.json`, then run `scripts/sync-marketplaces.sh` to update the Copilot copy. CI fails if they drift apart.

Plugins share one manifest (`.claude-plugin/plugin.json`) and one skill format (`skills/<name>/SKILL.md`), so a plugin is written once and works in both tools.

## Available plugins

| Plugin | Description |
| ------ | ----------- |
| `hello-plugin` | Starter example with one skill; use as a template |
| `squad` | Eleven-agent software development team covering the whole lifecycle, led by Mira ([details](plugins/squad/README.md)) |

## Adding a plugin

See [docs/adding-a-plugin.md](docs/adding-a-plugin.md).
