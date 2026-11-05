# Adding a plugin

1. Copy the template:

   ```bash
   cp -r plugins/hello-plugin plugins/my-new-plugin
   ```

2. Edit `plugins/my-new-plugin/.claude-plugin/plugin.json` (name, description, version, author). Copilot CLI also reads this location for compatibility with Claude plugin layouts, so one manifest serves both tools.

3. Add or replace content. Keep it to formats both tools understand where you can:

   | Folder / file      | Purpose                         | Claude | Copilot |
   | ------------------ | ------------------------------- | ------ | ------- |
   | `skills/`          | Skills (`<name>/SKILL.md`)      | yes    | yes     |
   | `agents/`          | Subagent definitions            | yes    | yes     |
   | `hooks/hooks.json` | Hooks on tool calls and events  | yes    | yes     |
   | `.mcp.json`        | MCP server configuration        | yes    | yes     |
   | `commands/`        | Slash commands (markdown files) | yes    | check   |

   Skills are the most portable piece: the `SKILL.md` format is the same in both. Agent, hook, and command file details can differ between the tools, so test anything beyond skills in both before relying on it.

4. Register it in `.claude-plugin/marketplace.json`:

   ```json
   {
     "name": "my-new-plugin",
     "description": "What it does",
     "version": "0.1.0",
     "source": "./plugins/my-new-plugin"
   }
   ```

5. Regenerate the Copilot catalog and commit:

   ```bash
   scripts/sync-marketplaces.sh
   git add -A && git commit -m "Add my-new-plugin"
   ```

6. Push. Users pick up the new plugin the next time they update the marketplace.

## Testing locally

Before pushing, add the marketplace from a local path in each tool:

```
/plugin marketplace add ./path/to/my-marketplace          # Claude Code
copilot plugin marketplace add ./path/to/my-marketplace   # Copilot CLI
```

Then install the plugin and invoke one of its skills to confirm it loads.

## Versioning

Bump `version` in both `plugin.json` and the marketplace entry when you ship changes, so users' installs update.
