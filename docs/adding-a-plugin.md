# Adding a plugin

1. Create a package directory under `plugins/`. Cross-client tools should have a separate package directory for each client.

2. Keep platform manifests and client-specific files in their package:

   - Claude Code package: `plugins/my-new-plugin-claude/.claude-plugin/plugin.json`
   - Copilot CLI and VS Code package: `plugins/my-new-plugin-copilot/plugin.json` using the Agent Plugins schema

   The Copilot manifest must declare the Agent Plugins `$schema` at the package root. Copilot-specific agents belong under `com.github.copilot/`; Claude-specific files stay in the Claude package.

3. Add or replace content. Keep it to formats both tools understand where you can:

   | Package content | Claude Code package | Copilot package |
   | --- | --- | --- |
   | `skills/<name>/SKILL.md` | source | generated counterpart |
   | `agents/*.agent.md` | source | generated under `com.github.copilot/agents/` |
   | Hooks | Claude-specific hooks | Copilot-specific hooks |

   Skills use the same portable `SKILL.md` format, but the two installable packages remain separate. Update the source package and use the owning plugin's sync command to regenerate its counterpart.

4. Register the Claude package in `.claude-plugin/marketplace.json` and the Copilot package in `.github/plugin/marketplace.json`:

   ```json
   {
       "name": "my-new-plugin-claude",
     "description": "What it does",
     "version": "0.1.0",
       "source": "./plugins/my-new-plugin-claude"
   }
   ```

5. Regenerate and validate catalogs:

   ```bash
   node scripts/sync-marketplaces.mjs
   ```

   For Product Delivery source changes, run `node scripts/sync-product-delivery.mjs` to regenerate its Copilot package.

6. Push. Users pick up the new plugin the next time they update the marketplace.

## Testing locally

Before pushing, add the marketplace from a local path in each tool:

```
   /plugin marketplace add ./path/to/my-marketplace          # Claude Code
   copilot plugin marketplace add ./path/to/my-marketplace   # Copilot CLI
```

Then install the plugin and invoke one of its skills to confirm it loads.

## Versioning

Bump the version in the relevant package manifest and its marketplace entry when you ship changes, so users' installs update.
