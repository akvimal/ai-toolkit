# Claude Code adapter

Each bundle folder that has `.claude-plugin/plugin.json` is a Claude Code plugin; the root `.claude-plugin/marketplace.json` lists them as the `vimal-ai` marketplace.

```
python scripts/install_claude.py        # dry run
python scripts/install_claude.py --run  # marketplace add/update, install plugins, copy personal skills
```

Or inside Claude Code:

```
/plugin marketplace add D:/workspace/ai-toolkit
/plugin install sdlc@vimal-ai
/reload-plugins
```

| Folder | Purpose |
|---|---|
| `personal-skills/` | Copied to `~/.claude/skills/` - un-prefixed shortcuts such as `/sdlc` |
| `project-settings.example.json` | What a project's `.claude/settings.json` looks like (the sdlc **init** skill writes it) |

Claude-only parts of a bundle: `.claude-plugin/`, `agents/`, `hooks/`. Everything in `skills/` is shared with other agents.
