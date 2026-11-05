# Adding a plugin

1. Copy the template:

   ```bash
   cp -r plugins/hello-plugin plugins/my-new-plugin
   ```

2. Edit `plugins/my-new-plugin/.claude-plugin/plugin.json` (name, description, version, author).

3. Add or replace content. A plugin can include any of:

   | Folder / file      | Purpose                              |
   | ------------------ | ------------------------------------ |
   | `skills/`          | Skills (`<name>/SKILL.md`)           |
   | `commands/`        | Slash commands (markdown files)      |
   | `agents/`          | Subagent definitions                 |
   | `hooks/hooks.json` | Hooks on tool calls and events       |
   | `.mcp.json`        | MCP server configuration             |

4. Register it in `.claude-plugin/marketplace.json`:

   ```json
   {
     "name": "my-new-plugin",
     "source": "./plugins/my-new-plugin",
     "description": "What it does",
     "version": "0.1.0"
   }
   ```

5. Commit and push. Users pick up the new plugin the next time they update the marketplace.

## Plugins hosted in other repos

A marketplace entry's `source` can also point at another GitHub repo instead of a local folder:

```json
{
  "name": "external-plugin",
  "source": { "source": "github", "repo": "owner/repo" },
  "description": "A plugin that lives in its own repo"
}
```

## Versioning

Bump `version` in both `plugin.json` and the marketplace entry when you ship changes, so users' installs update.
