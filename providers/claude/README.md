# Claude Code adapter

Each bundle folder that has `.claude-plugin/plugin.json` is a Claude Code plugin; the root `.claude-plugin/marketplace.json` lists them as the `vimal-ai` marketplace.

Install the released version (`stable` branch):

```
python scripts/install_claude.py        # dry run
python scripts/install_claude.py --run  # add or update the marketplace, install/update 'scope: user' bundles
python scripts/install_claude.py --run --bundle sdlc --project <path>   # enable a bundle in one project
```

Or inside Claude Code:

```
/plugin marketplace add akvimal/ai-toolkit#stable
/plugin install sdlc@vimal-ai      # choose project scope for sdlc
/reload-plugins
```

To try unreleased work, load a bundle for one session without installing: `claude --plugin-dir <repo>/bundles/sdlc`.

| Folder | Purpose |
|---|---|
| `personal-skills/` | Copied to `~/.claude/skills/` for `scope: user` bundles - un-prefixed shortcuts. A project gets `/sdlc` from the **init** skill |
| `project-settings.example.json` | What a project's `.claude/settings.json` looks like (the sdlc **init** skill writes it) |

Claude-only parts of a bundle: `.claude-plugin/`, `agents/`, `hooks/`. Everything in `skills/` is shared with other agents.
