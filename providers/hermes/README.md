# Hermes Agent adapter

Hermes reads the toolkit's skills straight from `bundles/*/skills/` - nothing is copied or built.

```
python scripts/install_hermes.py          # dry run
python scripts/install_hermes.py --write  # adds external_dirs + copies skill bundles (backs up config.yaml)
```

Run it where Hermes runs (inside WSL if Hermes is in WSL - the script writes the paths it sees, e.g. `/mnt/d/workspace/ai-toolkit/...`).

| Toolkit piece | In Hermes |
|---|---|
| `bundles/<b>/skills/*` | Loaded via `skills.external_dirs`; each skill is `/<skill-name>` |
| `bundles/<b>/hermes/<b>.yaml` | Skill bundle in `~/.hermes/skill-bundles/` → `/<b>` (e.g. `/sdlc`) |
| Claude agents (`agents/*.md`) | Not used. Skills point to the same brief in their `references/` folder for delegated tasks |
| Claude hooks | Not used. `git-hooks/` guard every agent at the git level |
| `model_need: strong` bundles | Use a capable provider (e.g. Anthropic via OAuth); small local models suit `light` bundles |

Project-level skills: Hermes also reads `<repo>/.agents/skills/` and `<repo>/.hermes/skills/`, but only after `hermes skills trust` in that repo.
