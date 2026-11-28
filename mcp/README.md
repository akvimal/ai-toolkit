# MCP servers

MCP is an open standard, so one definition serves every agent. Keep shared server definitions in `servers.json` (no secrets - use `${ENV_VAR}` placeholders) and reference them from each agent:

| Agent | Where it goes |
|---|---|
| Claude Code | A bundle's `.mcp.json` (ships with the plugin), or a project's `.mcp.json` |
| Hermes | `mcp_servers` in `~/.hermes/config.yaml` (check your Hermes version's docs for the exact key) |

Add a server here first, then wire it into the agents that need it.
