# my-marketplace

A personal marketplace for plugins, skills, and other tools.

## Install

Add the marketplace (replace `YOUR-USERNAME` with your GitHub username):

```
/plugin marketplace add YOUR-USERNAME/my-marketplace
```

Then install a plugin from it:

```
/plugin install hello-plugin@my-marketplace
```

## Layout

```
my-marketplace/
├── .claude-plugin/
│   └── marketplace.json      # Catalog of everything installable
├── plugins/
│   └── hello-plugin/         # Starter example plugin (copy as a template)
├── skills/                   # Standalone skills not yet packaged as plugins
├── docs/
│   └── adding-a-plugin.md    # How to add new plugins
└── README.md
```

## Available plugins

| Plugin | Description |
| ------ | ----------- |
| `hello-plugin` | Starter example with one skill; use as a template |

## Adding a plugin

See [docs/adding-a-plugin.md](docs/adding-a-plugin.md).
